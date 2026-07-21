"""
Step 1: Explore the Air Quality Dataset
Run: python 01_explore_dataset.py
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

print("=" * 60)
print("🔍 EXPLORING AIR QUALITY DATASET")
print("=" * 60)

# Load the dataset
data_path = os.path.join('data', 'raw', 'city_day.csv')
print(f"\n📂 Loading dataset from: {data_path}")

try:
    df = pd.read_csv(data_path)
    print(f"✅ Dataset loaded successfully!")
    print(f"   Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    
    print("\n📊 FIRST FEW ROWS:")
    print(df.head())
    
    print("\n📋 COLUMN INFORMATION:")
    print(df.info())
    
    print("\n📈 BASIC STATISTICS:")
    print(df.describe())
    
    print("\n🏙️ CITIES IN DATASET:")
    cities = df['City'].unique()
    print(f"   Total: {len(cities)} cities")
    for i, city in enumerate(sorted(cities), 1):
        print(f"   {i:2d}. {city}")
    
    print("\n📅 DATE RANGE:")
    df['Date'] = pd.to_datetime(df['Date'])
    print(f"   From: {df['Date'].min()}")
    print(f"   To:   {df['Date'].max()}")
    print(f"   Total days: {(df['Date'].max() - df['Date'].min()).days} days")
    
    print("\n❓ MISSING VALUES:")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df)) * 100
    missing_df = pd.DataFrame({
        'Missing Count': missing,
        'Percentage': missing_pct
    })
    print(missing_df[missing_df['Missing Count'] > 0].sort_values('Percentage', ascending=False))
    
    print("\n🎯 TARGET VARIABLE (AQI) DISTRIBUTION:")
    print(df['AQI'].describe())
    
    print("\n🏷️ AQI CATEGORIES:")
    if 'AQI_Bucket' in df.columns:
        print(df['AQI_Bucket'].value_counts())
    
    print("\n💾 SAVING EXPLORATION SUMMARY...")
    summary = {
        'Total Rows': df.shape[0],
        'Total Columns': df.shape[1],
        'Total Cities': len(cities),
        'Date Range': f"{df['Date'].min()} to {df['Date'].max()}",
        'Features': list(df.columns),
        'Missing Values': missing.to_dict()
    }
    
    # Save summary to file
    with open('data/dataset_summary.txt', 'w') as f:
        for key, value in summary.items():
            f.write(f"{key}: {value}\n")
    
    print("✅ Exploration complete! Summary saved to 'data/dataset_summary.txt'")
    
except FileNotFoundError:
    print(f"❌ Error: File not found at {data_path}")
    print("   Please make sure city_day.csv is in data/raw/ folder")
except Exception as e:
    print(f"❌ Error: {e}")