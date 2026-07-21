"""
Step 4: Train XGBoost Model on Engineered Features
Run: python 04_train_xgboost.py
"""

import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

print("=" * 60)
print("🤖 TRAINING XGBOOST MODEL")
print("=" * 60)

# Load engineered dataset
data_path = os.path.join('data', 'processed', 'engineered_features.csv')
df = pd.read_csv(data_path)
print(f"\n📂 Loaded {len(df)} rows with {df.shape[1]} columns")

# Define features and target
target = 'AQI'
# Exclude non-feature columns
exclude_cols = ['City', 'Date', 'Season', target]
feature_cols = [col for col in df.columns if col not in exclude_cols]

X = df[feature_cols]
y = df[target]

print(f"\n📊 Feature matrix shape: {X.shape}")
print(f"🎯 Target vector shape: {y.shape}")
print(f"\n🔍 Features used ({len(feature_cols)} total):")
print(feature_cols[:10])  # Show first 10 features

# Split data into train and test sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, shuffle=True
)

print(f"\n📈 Train set: {X_train.shape[0]} samples")
print(f"📉 Test set: {X_test.shape[0]} samples")

# Scale the features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print("✅ Features scaled")

# Create XGBoost model with best parameters
model = xgb.XGBRegressor(
    n_estimators=300,
    max_depth=8,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    n_jobs=-1
)

print("\n🚀 Training XGBoost model...")
model.fit(
    X_train_scaled, y_train,
    eval_set=[(X_test_scaled, y_test)],
    verbose=False
)
print("✅ Model training complete!")

# Make predictions
y_pred_train = model.predict(X_train_scaled)
y_pred_test = model.predict(X_test_scaled)

# Calculate metrics
train_r2 = r2_score(y_train, y_pred_train)
test_r2 = r2_score(y_test, y_pred_test)
train_mae = mean_absolute_error(y_train, y_pred_train)
test_mae = mean_absolute_error(y_test, y_pred_test)
train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))

print("\n" + "=" * 50)
print("📊 MODEL PERFORMANCE")
print("=" * 50)
print(f"\n{'Metric':<20} {'Train':<15} {'Test':<15}")
print("-" * 50)
print(f"{'R² Score':<20} {train_r2:.4f} ({train_r2*100:.2f}%)  {test_r2:.4f} ({test_r2*100:.2f}%)")
print(f"{'MAE (AQI points)':<20} {train_mae:.2f}          {test_mae:.2f}")
print(f"{'RMSE (AQI points)':<20} {train_rmse:.2f}          {test_rmse:.2f}")

# Cross-validation score
cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
print(f"\n📊 Cross-validation R² scores: {cv_scores}")
print(f"Mean CV R²: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")

# Feature importance
feature_importance = pd.DataFrame({
    'feature': feature_cols,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

print("\n🔍 TOP 10 IMPORTANT FEATURES:")
print(feature_importance.head(10).to_string(index=False))

# Save the model and scaler
models_dir = 'models'
os.makedirs(models_dir, exist_ok=True)

model_path = os.path.join(models_dir, 'xgboost_aqi_model.pkl')
scaler_path = os.path.join(models_dir, 'scaler.pkl')
feature_names_path = os.path.join(models_dir, 'feature_names.txt')

joblib.dump(model, model_path)
joblib.dump(scaler, scaler_path)

with open(feature_names_path, 'w') as f:
    for feat in feature_cols:
        f.write(f"{feat}\n")

print(f"\n💾 Model saved to: {model_path}")
print(f"💾 Scaler saved to: {scaler_path}")
print(f"💾 Feature names saved to: {feature_names_path}")

# Save feature importance
feature_importance.to_csv(os.path.join(models_dir, 'feature_importance.csv'), index=False)

# Compare with your previous model
print("\n" + "=" * 50)
print("📈 COMPARISON WITH PREVIOUS MODEL")
print("=" * 50)
print(f"\n{'Metric':<20} {'Previous Model':<15} {'New Model':<15}")
print("-" * 50)
print(f"{'R² Score':<20} {'99.71%':<15} {test_r2*100:.2f}%")
print(f"{'MAE':<20} {'1.67':<15} {test_mae:.2f}")
print(f"{'Cities':<20} {'5':<15} {'26':<15}")
print(f"{'Samples':<20} {'1,440':<15} {'27,288':<15}")
print(f"{'Features':<20} {'17':<15} {'77':<15}")

# Test prediction example
print("\n🔮 TEST PREDICTION EXAMPLE:")
sample_idx = 0
sample_features = X_test.iloc[sample_idx:sample_idx+1]
sample_scaled = scaler.transform(sample_features)
sample_pred = model.predict(sample_scaled)[0]
sample_actual = y_test.iloc[sample_idx]

print(f"Actual AQI: {sample_actual:.1f}")
print(f"Predicted AQI: {sample_pred:.1f}")
print(f"Error: {abs(sample_actual - sample_pred):.1f} AQI points")

print("\n✅ Training complete!")