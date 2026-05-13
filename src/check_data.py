import pandas as pd

# loading the merged dataset
df = pd.read_csv('data/processed/merged_data.csv')

# basic shape check
print(f"Total rows: {df.shape[0]}")
print(f"Total columns: {df.shape[1]}")

# what countries do we have
print(f"\nCountries in dataset ({df['country'].nunique()} total):")
for country in sorted(df['country'].unique()):
    print(f"  - {country}")

# date range
print(f"\nDate range: {df['week_start_date'].min()} to {df['week_start_date'].max()}")

# check temperature and humidity look sensible
print(f"\nTemperature range: {df['avg_temperature'].min():.1f}°C to {df['avg_temperature'].max():.1f}°C")
print(f"Humidity range: {df['avg_humidity'].min():.1f}% to {df['avg_humidity'].max():.1f}%")

# check confirmed cases
print(f"\nConfirmed cases range: {df['confirmed_cases'].min()} to {df['confirmed_cases'].max()}")
print(f"Total confirmed cases across all rows: {df['confirmed_cases'].sum():,.0f}")

print(f"\nSample row for United Kingdom, England:")
print(df[df['country'] == 'United Kingdom, England'].head(1).to_string())

print(f"\nSample row for Australia:")
print(df[df['country'] == 'Australia'].head(1).to_string())