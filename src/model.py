import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
import os

os.makedirs('outputs/charts', exist_ok=True)
os.makedirs('outputs/tables', exist_ok=True)

# 1. loading the merged dataset
df = pd.read_csv('data/processed/merged_data.csv')
df['week_start_date'] = pd.to_datetime(df['week_start_date'])

print("Linear Regression Flu Forecasting")
print(f"Loaded {df.shape[0]} rows")

# 2. picking a country to forecast
# using the USA as it has the most complete data
FORECAST_COUNTRY = 'United States of America'

country_df = df[df['country'] == FORECAST_COUNTRY].copy()
country_df = country_df.sort_values('week_start_date')

print(f"\nForecasting for: {FORECAST_COUNTRY}")
print(f"Rows available: {len(country_df)}")

# 3. preparing features for the model
# using week number, year and temperature as input features
# and confirmed cases as the thing we want to predict
country_df['week_num'] = range(len(country_df))

features = ['week_num', 'week', 'avg_temperature', 'avg_humidity']
target = 'confirmed_cases'

X = country_df[features]
y = country_df[target]

# 4. splitting into training and test sets
train = country_df[country_df['week_start_date'] < '2025-01-01']
test = country_df[country_df['week_start_date'] >= '2025-01-01']

X_train = train[features]
y_train = train[target]
X_test = test[features]
y_test = test[target]

print(f"\nTraining rows: {len(train)}")
print(f"Test rows: {len(test)}")

# 5. training the linear regression model
model = LinearRegression()
model.fit(X_train, y_train)

# 6. making predictions on the test set
predictions = model.predict(X_test)
predictions = np.maximum(predictions, 0)

# 7. evaluating the model
from sklearn.metrics import mean_absolute_error, r2_score

mae = mean_absolute_error(y_test, predictions)
r2 = r2_score(y_test, predictions)

print(f"\nModel performance:")
print(f"Mean Absolute Error: {mae:,.0f} cases")
print(f"R² Score: {r2:.3f}")

# 8. plotting actual vs predicted
plt.figure(figsize=(14, 5))
plt.plot(test['week_start_date'], y_test.values, 
         label='Actual Cases', color='#0D9488', linewidth=2)
plt.plot(test['week_start_date'], predictions, 
         label='Predicted Cases', color='#B91C1C', linewidth=2, linestyle='--')
plt.title(f'Actual vs Predicted Flu Cases - {FORECAST_COUNTRY} (2025-2026)', 
          fontsize=14, fontweight='bold')
plt.xlabel('Date')
plt.ylabel('Confirmed Cases')
plt.legend()
plt.tight_layout()
plt.savefig('outputs/charts/forecast.png', dpi=150)
plt.close()
print("\nSaved forecast chart to outputs/charts/forecast.png")

# 9. saving predictions
results = test[['week_start_date', 'confirmed_cases']].copy()
results['predicted_cases'] = predictions.astype(int)
results.to_csv('outputs/tables/forecast_results.csv', index=False)
print("Saved forecast results to outputs/tables/forecast_results.csv")