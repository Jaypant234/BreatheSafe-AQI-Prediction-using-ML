"""
Step 3: Feature Engineering for AQI Prediction
Run: python 03_feature_engineering.py
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

print("=" * 60)
print("🔧 FEATURE ENGINEERING FOR AQI PREDICTION")
print("=" * 60)

# Load cleaned data
data_path = os.path.join('data', 'processed', 'cleaned_city_data.csv')
df = pd.read_csv(data_path, parse_dates=['Date'])
print(f"\n📂 Loaded {len(df)} rows")

# Handle remaining missing values (PM10 and O3)
print("\n📊 Handling remaining missing values...")

# For PM10 - fill with city median (more robust than mean)
for city in df['City'].unique():
    city_mask = df['City'] == city
    city_median_pm10 = df.loc[city_mask, 'PM10'].median()
    df.loc[city_mask, 'PM10'] = df.loc[city_mask, 'PM10'].fillna(city_median_pm10)
    
    # For O3 - fill with city median
    city_median_o3 = df.loc[city_mask, 'O3'].median()
    df.loc[city_mask, 'O3'] = df.loc[city_mask, 'O3'].fillna(city_median_o3)

print("✅ Handled remaining missing values")

# ============================================
# 1. TIME-BASED FEATURES
# ============================================
print("\n⏰ Creating time-based features...")

df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
df['Day'] = df['Date'].dt.day
df['DayOfWeek'] = df['Date'].dt.dayofweek  # Monday=0, Sunday=6
df['Weekend'] = (df['DayOfWeek'] >= 5).astype(int)  # 1 if weekend, else 0

# Season (India-specific)
def get_season(month):
    if month in [12, 1, 2]:
        return 'Winter'
    elif month in [3, 4, 5]:
        return 'Summer'
    elif month in [6, 7, 8, 9]:
        return 'Monsoon'
    else:  # 10, 11
        return 'Post-Monsoon'

df['Season'] = df['Month'].apply(get_season)

# Quarter
df['Quarter'] = df['Date'].dt.quarter

print(f"✅ Added: Year, Month, Day, DayOfWeek, Weekend, Season, Quarter")

# ============================================
# 2. POLLUTANT RATIOS (Feature Interactions)
# ============================================
print("\n🧪 Creating pollutant ratios...")

# PM2.5/PM10 ratio (indicates source: vehicles vs dust)
df['PM25_PM10_Ratio'] = df['PM2.5'] / df['PM10']
df['PM25_PM10_Ratio'] = df['PM25_PM10_Ratio'].replace([np.inf, -np.inf], np.nan)
df['PM25_PM10_Ratio'] = df['PM25_PM10_Ratio'].fillna(0.5)  # Default ratio

# NO2/CO ratio (traffic indicator)
df['NO2_CO_Ratio'] = df['NO2'] / df['CO']
df['NO2_CO_Ratio'] = df['NO2_CO_Ratio'].replace([np.inf, -np.inf], np.nan)
df['NO2_CO_Ratio'] = df['NO2_CO_Ratio'].fillna(1.0)

# O3/NO2 ratio (photochemical reaction indicator)
df['O3_NO2_Ratio'] = df['O3'] / df['NO2']
df['O3_NO2_Ratio'] = df['O3_NO2_Ratio'].replace([np.inf, -np.inf], np.nan)
df['O3_NO2_Ratio'] = df['O3_NO2_Ratio'].fillna(0.5)

print(f"✅ Added: PM25/PM10, NO2/CO, O3/NO2 ratios")

# ============================================
# 3. LAGGED FEATURES (Previous day values)
# ============================================
print("\n📉 Creating lagged features...")

# Sort before creating lags
df = df.sort_values(['City', 'Date'])

# Create lag features for each city
for city in df['City'].unique():
    city_mask = df['City'] == city
    for col in ['PM2.5', 'PM10', 'NO2', 'CO', 'O3', 'SO2', 'AQI']:
        df.loc[city_mask, f'{col}_Lag1'] = df.loc[city_mask, col].shift(1)
        df.loc[city_mask, f'{col}_Lag2'] = df.loc[city_mask, col].shift(2)
        df.loc[city_mask, f'{col}_Lag3'] = df.loc[city_mask, col].shift(3)

print("✅ Added 3-day lag features for all pollutants")

# ============================================
# 4. ROLLING STATISTICS (7-day averages)
# ============================================
print("\n📊 Creating rolling statistics...")

for city in df['City'].unique():
    city_mask = df['City'] == city
    for col in ['PM2.5', 'PM10', 'AQI']:
        # 7-day rolling average
        df.loc[city_mask, f'{col}_Rolling7'] = (
            df.loc[city_mask, col].rolling(window=7, min_periods=3).mean()
        )
        # 7-day rolling max
        df.loc[city_mask, f'{col}_Rolling7_Max'] = (
            df.loc[city_mask, col].rolling(window=7, min_periods=3).max()
        )

print("✅ Added 7-day rolling averages and maximums")

# ============================================
# 5. CYCLICAL ENCODING (for time features)
# ============================================
print("\n🔄 Creating cyclical features...")

# Month cyclical encoding (so December is close to January)
df['Month_Sin'] = np.sin(2 * np.pi * df['Month'] / 12)
df['Month_Cos'] = np.cos(2 * np.pi * df['Month'] / 12)

# Day of week cyclical encoding
df['DayOfWeek_Sin'] = np.sin(2 * np.pi * df['DayOfWeek'] / 7)
df['DayOfWeek_Cos'] = np.cos(2 * np.pi * df['DayOfWeek'] / 7)

print("✅ Added cyclical encodings for month and day of week")

# ============================================
# 6. ONE-HOT ENCODING for categorical variables
# ============================================
print("\n🏷️ Creating one-hot encodings...")

# One-hot encode Season
season_dummies = pd.get_dummies(df['Season'], prefix='Season')
df = pd.concat([df, season_dummies], axis=1)

# One-hot encode City (for city-specific patterns)
city_dummies = pd.get_dummies(df['City'], prefix='City')
df = pd.concat([df, city_dummies], axis=1)

print(f"✅ Added {len(season_dummies.columns)} season features")
print(f"✅ Added {len(city_dummies.columns)} city features")

# ============================================
# 7. FINAL CLEANUP
# ============================================
print("\n🧹 Final cleanup...")

# Drop rows with NaN from lag features (first 3 days of each city)
initial_rows = len(df)
df = df.dropna()
print(f"✅ Dropped {initial_rows - len(df)} rows with NaN from lag features")
print(f"✅ Final dataset: {len(df)} rows")

# Show all features
print("\n📋 FINAL FEATURES:")
feature_cols = [col for col in df.columns if col not in ['Date', 'City', 'Season']]
print(f"Total features: {len(feature_cols)}")
print("\nFeature categories:")
print("- Target: AQI")
print(f"- Pollutant features: {len([c for c in feature_cols if c in ['PM2.5','PM10','NO2','CO','O3','SO2']])}")
print(f"- Time features: {len([c for c in feature_cols if 'Year' in c or 'Month' in c or 'Day' in c or 'Week' in c])}")
print(f"- Ratio features: {len([c for c in feature_cols if 'Ratio' in c])}")
print(f"- Lag features: {len([c for c in feature_cols if 'Lag' in c])}")
print(f"- Rolling features: {len([c for c in feature_cols if 'Rolling' in c])}")
print(f"- Cyclical features: {len([c for c in feature_cols if 'Sin' in c or 'Cos' in c])}")
print(f"- One-hot features: {len([c for c in feature_cols if 'Season_' in c or 'City_' in c])}")

# Save the engineered dataset
output_path = os.path.join('data', 'processed', 'engineered_features.csv')
df.to_csv(output_path, index=False)
print(f"\n💾 Saved engineered dataset to: {output_path}")

# Show sample of final data
print("\n📊 SAMPLE OF FINAL DATA:")
print(df[['City', 'Date', 'AQI'] + feature_cols[:5]].head())

print("\n✅ Feature engineering complete!")