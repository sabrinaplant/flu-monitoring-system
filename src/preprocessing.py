import pandas as pd
import openmeteo_requests
import requests
import numpy as np
import os
import time
from retry_requests import retry

# 1. loading it in
df = pd.read_csv('data/raw/VIW_FNT.csv')
print(f"Raw dataset: {df.shape[0]} rows, {df.shape[1]} columns")

# 2. selecting only the columns needed
# only keeping the columns relevant to the analysis
columns_to_keep = [
    'WHOREGION',              # WHO region 
    'HEMISPHERE',             # Northern or Southern hemisphere
    'COUNTRY_AREA_TERRITORY', # Country name
    'ISO_WEEKSTARTDATE',      # Date the reporting week started
    'ISO_YEAR',               # Year
    'ISO_WEEK',               # Week number
    'INF_ALL',                # Total confirmed influenza cases
    'ILI_ACTIVITY'            # Influenza-like illness activity level
]

df = df[columns_to_keep]
print(f"After selecting columns: {df.shape[0]} rows, {df.shape[1]} columns")

# 3. renaming the columns
df = df.rename(columns={
    'WHOREGION': 'who_region',
    'HEMISPHERE': 'hemisphere',
    'COUNTRY_AREA_TERRITORY': 'country',
    'ISO_WEEKSTARTDATE': 'week_start_date',
    'ISO_YEAR': 'year',
    'ISO_WEEK': 'week',
    'INF_ALL': 'confirmed_cases',
    'ILI_ACTIVITY': 'ili_activity'
})

# 4. fixing the date
# converting the date column from text to an actual date format
df['week_start_date'] = pd.to_datetime(df['week_start_date'])
print(f"Date range: {df['week_start_date'].min()} to {df['week_start_date'].max()}")

# 5. handling missing values
# for confirmed cases fill missing with 0
# missing likely means no report, not zero cases
# ill flag this in analysis
df['confirmed_cases'] = df['confirmed_cases'].fillna(0)

# for ILI activity fill missing with Unknown
df['ili_activity'] = df['ili_activity'].fillna('Unknown')

print(f"Missing values remaining:\n{df.isnull().sum()}")

# 6. remove duplicate rows
before = len(df)
df = df.drop_duplicates()
after = len(df)
print(f"Removed {before - after} duplicate rows")

# 6b. handling country duplicates
# some countries like UK report data from multiple sources
# keeping the row with the highest confirmed cases for each country/week combination
df = df.sort_values('confirmed_cases', ascending=False)
df = df.drop_duplicates(subset=['country', 'year', 'week'], keep='first')
df = df.sort_values(['country', 'week_start_date'])
print(f"After removing country/week duplicates: {df.shape[0]} rows")

# 7. saving the cleaned dataset
df.to_csv('data/processed/flunet_cleaned.csv', index=False)
print(f"\nCleaned dataset saved: {df.shape[0]} rows, {df.shape[1]} columns")
print("Saved to data/processed/flunet_cleaned.csv")

# 8. weather data from open-meteo
# picking a selection of countries across each WHO region
# using their coordinates to pull weather data from the api
COUNTRIES = {
    "United Kingdom, England": (51.5, -0.1),
    "Germany": (52.5, 13.4),
    "France": (48.9, 2.3),
    "Italy": (41.9, 12.5),
    "Spain": (40.4, -3.7),
    "United States of America": (38.9, -77.0),
    "Canada": (45.4, -75.7),
    "Brazil": (-15.8, -47.9),
    "Mexico": (19.4, -99.1),
    "Argentina": (-34.6, -58.4),
    "China": (39.9, 116.4),
    "Japan": (35.7, 139.7),
    "India": (28.6, 77.2),
    "Australia": (-35.3, 149.1),
    "South Africa": (-25.7, 28.2),
    "Nigeria": (9.1, 7.5),
    "Egypt": (30.1, 31.2),
    "Saudi Arabia": (24.7, 46.7),
    "Russian Federation": (55.8, 37.6),
    "Indonesia": (-6.2, 106.8)
}

# setting up the api client
session = requests.Session()
retry_session = retry(session, retries=5, backoff_factor=0.2)
openmeteo = openmeteo_requests.Client(session=retry_session)

# empty list to collect all the weather dataframes before combining
all_weather = []

# looping through each country and fetching its historical weather
for country, (lat, lon) in COUNTRIES.items():

    # create a safe filename from the country name
    safe_name = country.replace(' ', '_').replace(',', '')
    save_path = f'data/processed/weather_{safe_name}.csv'

    
    if os.path.exists(save_path):
        print(f"Loading cached data for {country}...")
        country_df = pd.read_csv(save_path)
        all_weather.append(country_df)
        continue

    print(f"Fetching weather data for {country}...")
    time.sleep(8)

    try:
        params = {
            "latitude": lat,
            "longitude": lon,
            "daily": ["temperature_2m_mean", "relative_humidity_2m_mean"],
            "start_date": "2010-01-01",
            "end_date": "2026-03-23",
            "timezone": "UTC"
        }

        responses = openmeteo.weather_api(
            "https://archive-api.open-meteo.com/v1/archive",
            params=params
        )
        response = responses[0]
        daily = response.Daily()

        # building a dataframe from the daily weather response
        weather_daily = pd.DataFrame({
            "date": pd.date_range(
                start=pd.to_datetime(daily.Time(), unit="s", utc=True),
                end=pd.to_datetime(daily.TimeEnd(), unit="s", utc=True),
                freq=pd.Timedelta(seconds=daily.Interval()),
                inclusive="left"
            ),
            "temperature": daily.Variables(0).ValuesAsNumpy(),
            "humidity": daily.Variables(1).ValuesAsNumpy()
        })

        # adding year and week columns so i can merge with the flu data
        weather_daily['date'] = weather_daily['date'].dt.tz_localize(None)
        weather_daily['year'] = weather_daily['date'].dt.isocalendar().year
        weather_daily['week'] = weather_daily['date'].dt.isocalendar().week

        # rolling up from daily to weekly averages to match flu data
        weather_weekly = weather_daily.groupby(['year', 'week']).agg(
            avg_temperature=('temperature', 'mean'),
            avg_humidity=('humidity', 'mean')
        ).reset_index()

        weather_weekly['country'] = country

        # save this country individually 
        weather_weekly.to_csv(save_path, index=False)
        print(f"Saved {country} to {save_path}")

        all_weather.append(weather_weekly)

    except Exception as e:
        print(f"Could not fetch data for {country}: {e}")

# combining all the individual country dataframes into one
weather_df = pd.concat(all_weather, ignore_index=True)
print(f"\nWeather data shape: {weather_df.shape}")

# 9. save the weather data
# saving the weather data separately in case i need it later
weather_df.to_csv('data/processed/weather_data.csv', index=False)
print("Weather data saved to data/processed/weather_data.csv")

# 10. merging flu and weather data together
# filtering flu data to 2010 onwards to match the weather data range
df = df[df['year'] >= 2010]
print(f"\nFlu data after filtering to 2010+: {df.shape[0]} rows")

# only keeping countries that i have weather data for
df = df[df['country'].isin(COUNTRIES.keys())]
print(f"Flu data after filtering to selected countries: {df.shape[0]} rows")

# merging on country, year and week
merged_df = df.merge(weather_df, on=['country', 'year', 'week'], how='left')
print(f"Merged dataset shape: {merged_df.shape}")
print(f"Missing values after merge:\n{merged_df.isnull().sum()}")

# 11. saving the merged dataset
# this is the final merged dataset that will be uploaded to s3
# and used for all the analysis going forward
merged_df.to_csv('data/processed/merged_data.csv', index=False)
print("\nMerged dataset saved to data/processed/merged_data.csv")