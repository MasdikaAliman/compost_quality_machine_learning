import pandas as pd
import numpy as np

# Set random seed for reproducibility
np.random.seed(42)

# Define the number of samples for each quality class
n_samples_per_class = 1000  # 500 Good Quality + 500 Bad Quality = 1000 total

# Generate Good Quality samples (within all ranges)
# Temperature: 22-40, Moisture: 30-65, pH: 6.5-7.8
good_temp = np.random.uniform(22, 40, n_samples_per_class)
good_moisture = np.random.uniform(30, 65, n_samples_per_class)
good_ph = np.random.uniform(6.5, 7.8, n_samples_per_class)

# Generate Bad Quality samples (outside at least one range)
bad_temp = []
bad_moisture = []
bad_ph = []

for _ in range(n_samples_per_class):
    # Randomly choose which parameter(s) will be out of range
    out_of_range = np.random.choice(['temp', 'moisture', 'ph', 'multiple'])
    
    if out_of_range == 'temp':
        # Temperature out of range (either < 22 or > 40)
        if np.random.random() < 0.5:
            bad_temp.append(np.random.uniform(10, 22))  # Below range
        else:
            bad_temp.append(np.random.uniform(40, 70))  # Above range
        bad_moisture.append(np.random.uniform(30, 65))  # Within range
        bad_ph.append(np.random.uniform(6.5, 7.8))      # Within range
    
    elif out_of_range == 'moisture':
        # Moisture out of range (either < 30 or > 65)
        bad_temp.append(np.random.uniform(22, 40))      # Within range
        if np.random.random() < 0.5:
            bad_moisture.append(np.random.uniform(10, 30))  # Below range
        else:
            bad_moisture.append(np.random.uniform(65, 80))  # Above range
        bad_ph.append(np.random.uniform(6.5, 7.8))      # Within range
    
    elif out_of_range == 'ph':
        # pH out of range (either < 6.5 or > 7.8)
        bad_temp.append(np.random.uniform(22, 40))      # Within range
        bad_moisture.append(np.random.uniform(30, 65))  # Within range
        if np.random.random() < 0.5:
            bad_ph.append(np.random.uniform(4.0, 6.5))  # Below range
        else:
            bad_ph.append(np.random.uniform(7.8, 9.5))  # Above range
    
    else:  # multiple parameters out of range
        # Randomly make 2 or 3 parameters out of range
        bad_temp.append(np.random.uniform(10, 70))
        bad_moisture.append(np.random.uniform(10, 80))
        bad_ph.append(np.random.uniform(4.0, 9.5))

bad_temp = np.array(bad_temp)
bad_moisture = np.array(bad_moisture)
bad_ph = np.array(bad_ph)

# Combine all data
temperature = np.concatenate([good_temp, bad_temp])
moisture = np.concatenate([good_moisture, bad_moisture])
ph = np.concatenate([good_ph, bad_ph])
quality = ['Good Quality'] * n_samples_per_class + ['Bad Quality'] * n_samples_per_class

# Create DataFrame
df = pd.DataFrame({
    'Temperature (℃)': np.round(temperature, 3),
    'Moisture content (%)': np.round(moisture, 4),
    'pH': np.round(ph, 4),
    'Quality': quality
})

# Shuffle the dataset
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Export to CSV
output_filename = 'quality_dataset.csv'
df.to_csv(output_filename, index=False)

print(f"Dataset created successfully!")
print(f"Total samples: {len(df)}")
print(f"\nQuality distribution:")
print(df['Quality'].value_counts())
print(f"\nData ranges:")
print(f"Temperature: {df['Temperature (℃)'].min():.2f} - {df['Temperature (℃)'].max():.2f} ℃")
print(f"Moisture: {df['Moisture content (%)'].min():.2f} - {df['Moisture content (%)'].max():.2f} %")
print(f"pH: {df['pH'].min():.2f} - {df['pH'].max():.2f}")
print(f"\nFirst few rows:")
print(df.head(10))
print(f"\nDataset saved as '{output_filename}'")