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