"""
Step 2: Clean and Prepare the Dataset
Run: python 02_clean_data.py
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

print("=" * 60)
print("🧹 CLEANING AIR QUALITY DATASET")
print("=" * 60)

# Load the dataset
data_path = os.path.join('data', 'raw', 'city_day.csv')
df = pd.read_csv(data_path)
print(f"\n📂 Loaded {len(df)} rows")

# Convert Date to datetime
df['Date'] = pd.to_datetime(df['Date'])
print("✅ Converted Date to datetime")

# Sort by City and Date
df = df.sort_values(['City', 'Date'])
print("✅ Sorted by City and Date")

# Check which columns we need (keep only relevant ones)
keep_columns = ['City', 'Date', 'PM2.5', 'PM10', 'NO2', 'CO', 'O3', 'SO2', 'AQI']
df = df[keep_columns]
print(f"✅ Kept essential columns: {keep_columns}")

print("\n📊 MISSING DATA BEFORE CLEANING:")
missing_before = df.isnull().sum()
print(missing_before)

# Method 1: Forward fill within each city (use previous day's value)
df_ffill = df.groupby('City').apply(lambda x: x.fillna(method='ffill'))
df_ffill = df_ffill.reset_index(level=0, drop=True)

# Method 2: Backward fill (use next day's value)
df_bfill = df_ffill.groupby('City').apply(lambda x: x.fillna(method='bfill'))
df_bfill = df_bfill.reset_index(level=0, drop=True)

# Method 3: If still missing, fill with city average
for col in ['PM2.5', 'PM10', 'NO2', 'CO', 'O3', 'SO2', 'AQI']:
    df_bfill[col] = df_bfill.groupby('City')[col].transform(
        lambda x: x.fillna(x.mean())
    )

df_cleaned = df_bfill

print("\n📊 MISSING DATA AFTER CLEANING:")
missing_after = df_cleaned.isnull().sum()
print(missing_after)

# Remove any remaining rows with missing AQI (target variable)
df_cleaned = df_cleaned.dropna(subset=['AQI'])
print(f"\n✅ Removed rows with missing AQI: {len(df_cleaned)} rows remaining")

# Basic statistics after cleaning
print("\n📈 CLEANED DATA STATISTICS:")
print(df_cleaned.describe())

# Save cleaned data
output_path = os.path.join('data', 'processed', 'cleaned_city_data.csv')
os.makedirs(os.path.join('data', 'processed'), exist_ok=True)
df_cleaned.to_csv(output_path, index=False)
print(f"\n💾 Saved cleaned data to: {output_path}")

# City-wise summary
print("\n🏙️ CITY-WISE DATA SUMMARY:")
city_summary = df_cleaned.groupby('City').agg({
    'Date': ['count', 'min', 'max'],
    'AQI': ['mean', 'min', 'max']
}).round(2)
print(city_summary)

# Save summary
city_summary.to_csv(os.path.join('data', 'processed', 'city_summary.csv'))
print("\n✅ Cleaning complete!")