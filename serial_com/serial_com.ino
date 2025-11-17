#include <OneWire.h>
#include <DallasTemperature.h>

#define PH_PIN 34  // ADC
// #define DMS_PIN 13
#define SOIL_PIN 13
#define ONE_WIRE_BUS 12


OneWire oneWire(ONE_WIRE_BUS);
DallasTemperature sensors(&oneWire);

enum state_ph_t {
  PH_IDLE,
  PH_START,
  PH_WAIT_DMS,
  PH_READ_ADC,
  PH_DONE
};


auto pH_tanah = 0.0;
unsigned int phTimer = 0;
const unsigned int dmsCaptureTime = 1000;
const unsigned int dmsReadyDelay = 500;
state_ph_t pH_State = PH_IDLE;
void calc_PH();

void setup() {
  Serial.begin(115200);
  // pinMode(DMS_PIN, OUTPUT);
  pinMode(PH_PIN, INPUT_PULLUP);
  pinMode(SOIL_PIN, INPUT);
  pinMode(ONE_WIRE_BUS, INPUT_PULLUP);
  analogReadResolution(10);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();  // Send the command to get temperatures
  // float temp = random(10, 40);  // 10.0 - 20.0
  // float humid = random(40, 60);  // 20.0 - 30.0
  // float ph = random(0, 12);  // 30.0 - 40.0

  int soil = (100 - ((analogRead(SOIL_PIN) / 1024.00) * 100));
  float temp = sensors.getTempCByIndex(0);
  // float ph  = calc_PH();
  calc_PH();
  Serial.print(temp, 2);
  Serial.print(",");

  Serial.print(soil);
  Serial.print(",");
  Serial.println(pH_tanah, 2);  // kirim dalam format: 12.34,23.45,34.56
  //  Serial.println(analogRead(SOIL_PIN));
  // delay(1000);
}

void calc_PH() {
  switch (pH_State) {
    case PH_IDLE:
      //Start PH measurement
      // analogReadResolution(10);
      // digitalWrite(DMS_PIN, LOW);
      pH_State = PH_WAIT_DMS;
      phTimer = millis();
      break;
    case PH_WAIT_DMS:
      if (millis() - phTimer >= dmsCaptureTime) {
        //10 detik terlewat, baca ADC
        float ADC = analogRead(PH_PIN);
         Serial.println("Nilai ADC Ph_tanah: " + String(ADC));
        // $y = 0.0242x + 4.957$
        // $y = -0.0693x + 7.3855
        // $y = 0.000112x^2 + 0.0177x + 5.135$
        // pH_tanah = (0.000112 * ADC * ADC) + (0.0177 * ADC) + 5.135;  // calibration formula
        pH_tanah = (0.0242 * ADC) + 4.957;  // calibration formula

        // digitalWrite(DMS_PIN, HIGH);          // deactivate DMS
        // analogReadResolution(12);             // restore resolution
        phTimer = millis();  // reset timer for post-read wait
        pH_State = PH_DONE;
      }
      break;

    case PH_DONE:
      if (millis() - phTimer >= dmsReadyDelay) {
        pH_State = PH_IDLE;
      }
      break;

    default:
      pH_State = PH_IDLE;
      break;
  }
}
