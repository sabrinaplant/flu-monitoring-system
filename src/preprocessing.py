import pandas as pd

# 1. LOAD 
df = pd.read_csv('data/raw/VIW_FNT.csv')
print(f"Raw dataset: {df.shape[0]} rows, {df.shape[1]} columns")

#  2. SELECT ONLY THE COLUMNS WE NEED 
# Only keeping the columns relevant to the analysis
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

#  3. RENAME COLUMNS
# Giving columns clearer, more readable names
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

#  4. FIX THE DATE COLUMN 
# Convert the date column from text to an actual date format
df['week_start_date'] = pd.to_datetime(df['week_start_date'])
print(f"Date range: {df['week_start_date'].min()} to {df['week_start_date'].max()}")

#  5. HANDLE MISSING VALUES 
# For confirmed cases — fill missing with 0
# missing likely means no report, not zero cases
# Ill flag this in analysis
df['confirmed_cases'] = df['confirmed_cases'].fillna(0)

# For ILI activity - fill missing with 'Unknown'
df['ili_activity'] = df['ili_activity'].fillna('Unknown')

print(f"Missing values remaining:\n{df.isnull().sum()}")

#  6. REMOVE DUPLICATE ROWS 
before = len(df)
df = df.drop_duplicates()
after = len(df)
print(f"Removed {before - after} duplicate rows")

#  7. SAVE THE CLEANED DATASET 
df.to_csv('data/processed/flunet_cleaned.csv', index=False)
print(f"\nCleaned dataset saved: {df.shape[0]} rows, {df.shape[1]} columns")
print("Saved to data/processed/flunet_cleaned.csv")