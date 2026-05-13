# created this file to double check the exact names of countries
import pandas as pd

df = pd.read_csv("data/processed/flunet_cleaned.csv")

for country in sorted(df["country"].unique()):
    if "king" in country.lower() or "britain" in country.lower() or "united" in country.lower():
        print(country)