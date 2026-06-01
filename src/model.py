import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
import os

os.makedirs('outputs/charts', exist_ok=True)
os.makedirs('outputs/tables', exist_ok=True)

# 1. loading the merged dataset
df = pd.read_csv('data/processed/merged_data.csv')
df['week_start_date'] = pd.to_datetime(df['week_start_date'])

print("Flu Forecasting Models")
print(f"Loaded {df.shape[0]} rows")

# 2. picking the USA as it has the most complete data
FORECAST_COUNTRY = 'United States of America'

country_df = df[df['country'] == FORECAST_COUNTRY].copy()
country_df = country_df.sort_values('week_start_date').reset_index(drop=True)

print(f"\nForecasting for: {FORECAST_COUNTRY}")
print(f"Rows available: {len(country_df)}")

# 3. preparing features for linear regression
country_df['week_num'] = range(len(country_df))
features = ['week_num', 'week', 'avg_temperature', 'avg_humidity']
target = 'confirmed_cases'

# 4. train test split - train on pre 2025, test on 2025 onwards
train = country_df[country_df['week_start_date'] < '2025-01-01']
test = country_df[country_df['week_start_date'] >= '2025-01-01'].copy()

X_train = train[features]
y_train = train[target]
X_test = test[features]
y_test = test[target]

print(f"\nTraining rows: {len(train)}")
print(f"Test rows: {len(test)}")

# 5. linear regression model
lr_model = LinearRegression()
lr_model.fit(X_train, y_train)
lr_predictions = lr_model.predict(X_test)
lr_predictions = np.maximum(lr_predictions, 0)

# 6. rolling average model
# using a 4 week rolling average from the training data
ROLLING_WINDOW = 4


rolling_predictions = []

for idx, row in test.iterrows():
    week_num = row['week']
    year = row['year']
    
    # get historical data for the same week number from training data
    historical = train[train['week'] == week_num]['confirmed_cases']
    
    if len(historical) > 0:
        # use the average of historical cases for that week
        rolling_pred = historical.tail(ROLLING_WINDOW).mean()
    else:
        rolling_pred = 0
    
    rolling_predictions.append(rolling_pred)

test['rolling_predictions'] = rolling_predictions
test['lr_predictions'] = lr_predictions

# 7. evaluating both models
lr_mae = mean_absolute_error(y_test, lr_predictions)
lr_r2 = r2_score(y_test, lr_predictions)

rolling_mae = mean_absolute_error(y_test, rolling_predictions)
rolling_r2 = r2_score(y_test, rolling_predictions)

print(f"\nLinear Regression performance:")
print(f"  MAE: {lr_mae:,.0f} cases")
print(f"  R²: {lr_r2:.3f}")

print(f"\nRolling Average performance:")
print(f"  MAE: {rolling_mae:,.0f} cases")
print(f"  R²: {rolling_r2:.3f}")

# 8. plotting both models vs actual
plt.figure(figsize=(14, 6))
plt.plot(test['week_start_date'], y_test.values,
         label='Actual Cases', color='#0D9488', linewidth=2)
plt.plot(test['week_start_date'], lr_predictions,
         label=f'Linear Regression (R²={lr_r2:.3f})',
         color='#B91C1C', linewidth=2, linestyle='--')
plt.plot(test['week_start_date'], rolling_predictions,
         label=f'Rolling Average (R²={rolling_r2:.3f})',
         color='#F59E0B', linewidth=2, linestyle=':')
plt.title(f'Actual vs Predicted Flu Cases - {FORECAST_COUNTRY} (2025-2026)',
          fontsize=14, fontweight='bold')
plt.xlabel('Date')
plt.ylabel('Confirmed Cases')
plt.legend()
plt.tight_layout()
plt.savefig('outputs/charts/forecast.png', dpi=150)
plt.close()
print("\nSaved forecast chart")

# 9. saving results
results = test[['week_start_date', 'confirmed_cases', 'lr_predictions', 'rolling_predictions']].copy()
results.columns = ['week_start_date', 'confirmed_cases', 'lr_predicted_cases', 'rolling_predicted_cases']
results.to_csv('outputs/tables/forecast_results.csv', index=False)
print("Saved forecast results")