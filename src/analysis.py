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


# 6. risk scoring system
# classifying each country into low, medium or high risk
# based on a combination of confirmed cases, ili activity and temperature
print("RISK SCORING SYSTEM")


# converting to numbers and treating Unknown as 0
df['ili_numeric'] = pd.to_numeric(df['ili_activity'], errors='coerce').fillna(0)

# get the most recent 52 weeks of data for risk scoring
latest_date = pd.to_datetime(df['week_start_date']).max()
one_year_ago = latest_date - pd.DateOffset(weeks=52)
df_recent = df[pd.to_datetime(df['week_start_date']) >= one_year_ago].copy()

print(f"Scoring based on data from {one_year_ago.date()} to {latest_date.date()}")

# aggregate to one row per country for the recent period
country_scores = df_recent.groupby('country').agg(
    avg_cases=('confirmed_cases', 'mean'),
    max_cases=('confirmed_cases', 'max'),
    avg_temperature=('avg_temperature', 'mean'),
    avg_ili=('ili_numeric', 'mean'),
    who_region=('who_region', 'first'),
    hemisphere=('hemisphere', 'first')
).reset_index()

# normalise each variable to a 0-1 scale
def normalise(series):
    if series.max() == series.min():
        return series * 0
    return (series - series.min()) / (series.max() - series.min())

country_scores['cases_score'] = normalise(country_scores['avg_cases'])
country_scores['max_cases_score'] = normalise(country_scores['max_cases'])

# for temperature I've inverted it so colder = higher risk score
country_scores['temp_score'] = 1 - normalise(country_scores['avg_temperature'])
country_scores['ili_score'] = normalise(country_scores['avg_ili'])

# combine into a weighted composite score
country_scores['risk_score'] = (
    country_scores['cases_score'] * 0.35 +
    country_scores['max_cases_score'] * 0.25 +
    country_scores['temp_score'] * 0.25 +
    country_scores['ili_score'] * 0.15
)

# classify into low medium high based on the composite score
def classify_risk(score):
    if score >= 0.6:
        return 'High'
    elif score >= 0.3:
        return 'Medium'
    else:
        return 'Low'

country_scores['risk_level'] = country_scores['risk_score'].apply(classify_risk)

# sort by risk score descending
country_scores = country_scores.sort_values('risk_score', ascending=False)

print("\nRisk classifications:")
print(country_scores[['country', 'risk_score', 'risk_level']].to_string(index=False))

# save the risk scores
country_scores.to_csv('outputs/tables/risk_scores.csv', index=False)
print("\nSaved risk scores to outputs/tables/risk_scores.csv")

# bar chart of risk scores
colors = country_scores['risk_level'].map({
    'High': '#B91C1C',
    'Medium': '#B45309', 
    'Low': '#22863A'
})

plt.figure(figsize=(14, 6))
bars = plt.bar(country_scores['country'], country_scores['risk_score'], color=colors)
plt.title('Regional Risk Scores (Last 52 Weeks)', fontsize=14, fontweight='bold')
plt.xlabel('Country')
plt.ylabel('Risk Score (0-1)')
plt.xticks(rotation=45, ha='right')

# adding a legend
from matplotlib.patches import Patch
legend_elements = [
    Patch(facecolor='#B91C1C', label='High Risk'),
    Patch(facecolor='#B45309', label='Medium Risk'),
    Patch(facecolor='#22863A', label='Low Risk')
]
plt.legend(handles=legend_elements)
plt.tight_layout()
plt.savefig('outputs/charts/risk_scores.png', dpi=150)
plt.close()
print("Saved risk scores chart")

