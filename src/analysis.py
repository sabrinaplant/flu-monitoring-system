import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

# creating an outputs folder to save all the charts and results
os.makedirs('outputs/charts', exist_ok=True)
os.makedirs('outputs/tables', exist_ok=True)

# 1. loading the merged dataset
df = pd.read_csv('data/processed/merged_data.csv')
print(f"Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")
print(f"Countries: {df['country'].nunique()}")
print(f"Date range: {df['week_start_date'].min()} to {df['week_start_date'].max()}")

# 2. time series analysis
# looking at how flu cases change over time globally
print("TIME SERIES ANALYSIS")

# group by year and week to get global weekly totals
weekly_totals = df.groupby(['year', 'week'])['confirmed_cases'].sum().reset_index()

# create a proper date column for plotting
weekly_totals['date'] = pd.to_datetime(
    weekly_totals['year'].astype(str) + '-W' + weekly_totals['week'].astype(str) + '-1',
    format='%Y-W%W-%w'
)

weekly_totals = weekly_totals.sort_values('date')

print(f"Peak week globally: {weekly_totals.loc[weekly_totals['confirmed_cases'].idxmax(), 'date'].date()}")
print(f"Peak cases in one week: {weekly_totals['confirmed_cases'].max():,.0f}")

# plot global flu trend over time
plt.figure(figsize=(14, 5))
plt.plot(weekly_totals['date'], weekly_totals['confirmed_cases'], 
         color='#0D9488', linewidth=0.8)
plt.title('Global Weekly Influenza Cases (2010-2026)', fontsize=14, fontweight='bold')
plt.xlabel('Date')
plt.ylabel('Confirmed Cases')
plt.tight_layout()
plt.savefig('outputs/charts/global_flu_trend.png', dpi=150)
plt.close()
print("Saved global flu trend chart")

# 3. seasonal analysis by hemisphere
# flu peaks at different times in northern vs southern hemisphere
print("SEASONAL ANALYSIS")

# average cases by week number for each hemisphere
seasonal = df.groupby(['hemisphere', 'week'])['confirmed_cases'].mean().reset_index()

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

for i, hemi in enumerate(['NH', 'SH']):
    data = seasonal[seasonal['hemisphere'] == hemi]
    axes[i].plot(data['week'], data['confirmed_cases'], color='#0D9488', linewidth=2)
    axes[i].set_title(f"{'Northern' if hemi == 'NH' else 'Southern'} Hemisphere", 
                      fontsize=12, fontweight='bold')
    axes[i].set_xlabel('Week of Year')
    axes[i].set_ylabel('Average Cases')

plt.suptitle('Seasonal Flu Patterns by Hemisphere', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('outputs/charts/seasonal_by_hemisphere.png', dpi=150)
plt.close()
print("Saved seasonal hemisphere chart")

# 4. correlation analysis
# looking at whether temperature and humidity relate to flu cases
print("CORRELATION ANALYSIS")

# only use rows where theres actual case numbers above zero
df_corr = df[df['confirmed_cases'] > 0].copy()

temp_corr = df_corr['confirmed_cases'].corr(df_corr['avg_temperature'])
humid_corr = df_corr['confirmed_cases'].corr(df_corr['avg_humidity'])

print(f"Correlation between temperature and flu cases: {temp_corr:.3f}")
print(f"Correlation between humidity and flu cases: {humid_corr:.3f}")

# scatter plot temperature vs cases
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].scatter(df_corr['avg_temperature'], df_corr['confirmed_cases'], 
                alpha=0.3, color='#0D9488', s=10)
axes[0].set_title('Temperature vs Flu Cases', fontsize=12, fontweight='bold')
axes[0].set_xlabel('Average Weekly Temperature (°C)')
axes[0].set_ylabel('Confirmed Cases')

axes[1].scatter(df_corr['avg_humidity'], df_corr['confirmed_cases'], 
                alpha=0.3, color='#028090', s=10)
axes[1].set_title('Humidity vs Flu Cases', fontsize=12, fontweight='bold')
axes[1].set_xlabel('Average Weekly Humidity (%)')
axes[1].set_ylabel('Confirmed Cases')

plt.suptitle('Environmental Correlations with Flu Activity', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('outputs/charts/correlation_analysis.png', dpi=150)
plt.close()
print("Saved correlation chart")

# 5. top countries by total cases
print(" COUNTRY ANALYSIS ")

country_totals = df.groupby('country')['confirmed_cases'].sum().sort_values(ascending=False)
print("\nTop 10 countries by total confirmed cases:")
print(country_totals.head(10).to_string())

# bar chart of top 10 countries
plt.figure(figsize=(12, 5))
country_totals.head(10).plot(kind='bar', color='#0D9488')
plt.title('Top 10 Countries by Total Confirmed Flu Cases (2010-2026)', 
          fontsize=14, fontweight='bold')
plt.xlabel('Country')
plt.ylabel('Total Confirmed Cases')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig('outputs/charts/top_countries.png', dpi=150)
plt.close()
print("Saved top countries chart")

print("\nAnalysis complete - all charts saved to outputs/charts/")