import pytest
import pandas as pd
import sys
import os

# adding src to the path so we can import from it
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# PREPROCESSING TESTS
# these tests check the cleaned dataset looks how it should

class TestPreprocessing:
    
    @pytest.fixture
    def cleaned_df(self):
        # loading the cleaned flu dataset before each test
        return pd.read_csv('data/processed/flunet_cleaned.csv')
    
    @pytest.fixture
    def merged_df(self):
        # loading the merged dataset before each test
        return pd.read_csv('data/processed/merged_data.csv')

    def test_cleaned_dataset_has_correct_columns(self, cleaned_df):
        # checking all 8 expected columns are present
        expected_columns = [
            'who_region', 'hemisphere', 'country',
            'week_start_date', 'year', 'week',
            'confirmed_cases', 'ili_activity'
        ]
        for col in expected_columns:
            assert col in cleaned_df.columns, f"Missing column: {col}"

    def test_cleaned_dataset_has_no_missing_values_in_key_columns(self, cleaned_df):
        # key columns should have no missing values after cleaning
        key_columns = ['who_region', 'hemisphere', 'country', 'week_start_date', 'year', 'week']
        for col in key_columns:
            assert cleaned_df[col].isnull().sum() == 0, f"Missing values found in {col}"

    def test_confirmed_cases_has_no_nulls(self, cleaned_df):
        # confirmed cases should have been filled with 0 during cleaning
        assert cleaned_df['confirmed_cases'].isnull().sum() == 0

    def test_ili_activity_unknown_filled(self, cleaned_df):
        # missing ILI activity should have been filled with Unknown
        assert cleaned_df['ili_activity'].isnull().sum() == 0

    def test_cleaned_dataset_row_count(self, cleaned_df):
        
        assert len(cleaned_df) > 100000
        assert len(cleaned_df) < 182598

    def test_merged_dataset_has_20_countries(self, merged_df):
        # merged dataset should have exactly 20 countries
        assert merged_df['country'].nunique() == 20

    def test_merged_dataset_has_correct_columns(self, merged_df):
        # checking all 10 expected columns are present after merge
        expected_columns = [
            'who_region', 'hemisphere', 'country', 'week_start_date',
            'year', 'week', 'confirmed_cases', 'ili_activity',
            'avg_temperature', 'avg_humidity'
        ]
        for col in expected_columns:
            assert col in merged_df.columns, f"Missing column after merge: {col}"

    def test_merged_dataset_no_missing_weather(self, merged_df):
        # after merge there should be no missing temperature or humidity values
        assert merged_df['avg_temperature'].isnull().sum() == 0
        assert merged_df['avg_humidity'].isnull().sum() == 0

    def test_merged_dataset_date_range(self, merged_df):
        # data should be from 2010 onwards
        assert merged_df['year'].min() >= 2010

    def test_no_negative_confirmed_cases(self, merged_df):
        # confirmed cases should never be negative
        assert (merged_df['confirmed_cases'] >= 0).all()

    def test_hemisphere_values_valid(self, merged_df):
        # hemisphere should only contain NH or SH
        valid_hemispheres = {'NH', 'SH'}
        assert set(merged_df['hemisphere'].unique()).issubset(valid_hemispheres)


# RISK SCORING TESTS
# these tests check the normalisation and classification logic

class TestRiskScoring:

    def test_normalisation_produces_values_between_0_and_1(self):
        # normalisation should always produce values between 0 and 1
        import numpy as np
        values = pd.Series([100, 200, 300, 400, 500])
        normalised = (values - values.min()) / (values.max() - values.min())
        assert normalised.min() >= 0
        assert normalised.max() <= 1

    def test_normalisation_min_is_zero(self):
        # the minimum value should always normalise to exactly 0
        values = pd.Series([10, 20, 30, 40, 50])
        normalised = (values - values.min()) / (values.max() - values.min())
        assert normalised.min() == 0.0

    def test_normalisation_max_is_one(self):
        # the maximum value should always normalise to exactly 1
        values = pd.Series([10, 20, 30, 40, 50])
        normalised = (values - values.min()) / (values.max() - values.min())
        assert normalised.max() == 1.0

    def test_high_risk_threshold(self):
        # scores above 0.6 should be classified as High
        score = 0.75
        if score >= 0.6:
            risk_level = 'High'
        elif score >= 0.3:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'
        assert risk_level == 'High'

    def test_medium_risk_threshold(self):
        # scores between 0.3 and 0.6 should be classified as Medium
        score = 0.45
        if score >= 0.6:
            risk_level = 'High'
        elif score >= 0.3:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'
        assert risk_level == 'Medium'

    def test_low_risk_threshold(self):
        # scores below 0.3 should be classified as Low
        score = 0.15
        if score >= 0.6:
            risk_level = 'High'
        elif score >= 0.3:
            risk_level = 'Medium'
        else:
            risk_level = 'Low'
        assert risk_level == 'Low'

    def test_risk_scores_loaded_correctly(self):
        # checking the saved risk scores file exists and has expected columns
        risk_df = pd.read_csv('outputs/tables/risk_scores.csv')
        assert 'country' in risk_df.columns
        assert 'risk_score' in risk_df.columns
        assert 'risk_level' in risk_df.columns

    def test_risk_scores_between_0_and_1(self):
        # all risk scores should be between 0 and 1
        risk_df = pd.read_csv('outputs/tables/risk_scores.csv')
        assert (risk_df['risk_score'] >= 0).all()
        assert (risk_df['risk_score'] <= 1).all()

    def test_risk_levels_valid(self):
        # risk levels should only be High Medium or Low
        risk_df = pd.read_csv('outputs/tables/risk_scores.csv')
        valid_levels = {'High', 'Medium', 'Low'}
        assert set(risk_df['risk_level'].unique()).issubset(valid_levels)

    def test_usa_is_high_risk(self):
        # USA should be classified as high risk based on recent data
        risk_df = pd.read_csv('outputs/tables/risk_scores.csv')
        usa_risk = risk_df[risk_df['country'] == 'United States of America']['risk_level'].values[0]
        assert usa_risk == 'High'


# FORECAST TESTS
# these tests check the forecast results file looks correct

class TestForecasting:

    @pytest.fixture
    def forecast_df(self):
        return pd.read_csv('outputs/tables/forecast_results.csv')

    def test_forecast_has_required_columns(self, forecast_df):
        # checking all expected columns exist in forecast results
        expected = ['week_start_date', 'confirmed_cases', 'lr_predicted_cases', 'rolling_predicted_cases']
        for col in expected:
            assert col in forecast_df.columns, f"Missing column: {col}"

    def test_no_negative_predictions(self, forecast_df):
        # predictions should never be negative
        assert (forecast_df['lr_predicted_cases'] >= 0).all()
        assert (forecast_df['rolling_predicted_cases'] >= 0).all()

    def test_forecast_covers_2025_onwards(self, forecast_df):
        # forecast should cover 2025 and 2026
        forecast_df['week_start_date'] = pd.to_datetime(forecast_df['week_start_date'])
        assert forecast_df['week_start_date'].dt.year.min() >= 2025