"""
Step 5: Update prediction function to use new model
Run this to create updated predict_aqi_simple.py
"""

# This will generate a new predict_aqi_simple.py that uses your trained model

new_predict_code = '''"""
Updated AQI Prediction Function
Uses XGBoost model trained on 26 cities (2015-2020 data)
"""

import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime

# Load model and scaler
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'xgboost_aqi_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), 'models', 'scaler.pkl')
FEATURES_PATH = os.path.join(os.path.dirname(__file__), 'models', 'feature_names.txt')

def load_model():
    """Load the trained XGBoost model and scaler"""
    try:
        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)
        with open(FEATURES_PATH, 'r') as f:
            feature_names = [line.strip() for line in f.readlines()]
        return model, scaler, feature_names
    except Exception as e:
        print(f"Warning: Error loading model: {e}")
        return None, None, None

def prepare_features(pollutants, city, current_time):
    """
    Prepare features for prediction
    pollutants: dict with PM2.5, PM10, NO2, CO, O3, SO2
    city: city name
    current_time: datetime object
    """
    
    # Basic features
    features = {
        'PM2.5': pollutants.get('pm2_5', 0),
        'PM10': pollutants.get('pm10', 0),
        'NO2': pollutants.get('no2', 0),
        'CO': pollutants.get('co', 0),
        'O3': pollutants.get('o3', 0),
        'SO2': pollutants.get('so2', 0),
        
        # Time features
        'Year': current_time.year,
        'Month': current_time.month,
        'Day': current_time.day,
        'DayOfWeek': current_time.weekday(),
        'Weekend': 1 if current_time.weekday() >= 5 else 0,
        'Quarter': (current_time.month - 1) // 3 + 1,
        
        # Lag features (use current values as proxy for now)
        'PM2.5_Lag1': pollutants.get('pm2_5', 0),
        'PM10_Lag1': pollutants.get('pm10', 0),
        'NO2_Lag1': pollutants.get('no2', 0),
        'CO_Lag1': pollutants.get('co', 0),
        'O3_Lag1': pollutants.get('o3', 0),
        'SO2_Lag1': pollutants.get('so2', 0),
        'AQI_Lag1': 100,  # Default, will be updated if we have history
        
        # Rolling features (use current as proxy)
        'PM2.5_Rolling7': pollutants.get('pm2_5', 0),
        'PM10_Rolling7': pollutants.get('pm10', 0),
        'AQI_Rolling7': 100,
        'AQI_Rolling7_Max': 100,
        
        # Ratios
        'PM25_PM10_Ratio': (pollutants.get('pm2_5', 1) / max(pollutants.get('pm10', 1), 0.1)),
        'NO2_CO_Ratio': (pollutants.get('no2', 1) / max(pollutants.get('co', 1), 0.1)),
        'O3_NO2_Ratio': (pollutants.get('o3', 1) / max(pollutants.get('no2', 1), 0.1)),
        
        # Cyclical features
        'Month_Sin': np.sin(2 * np.pi * current_time.month / 12),
        'Month_Cos': np.cos(2 * np.pi * current_time.month / 12),
        'DayOfWeek_Sin': np.sin(2 * np.pi * current_time.weekday() / 7),
        'DayOfWeek_Cos': np.cos(2 * np.pi * current_time.weekday() / 7),
    }
    
    # Season one-hot
    month = current_time.month
    if month in [12, 1, 2]:
        features['Season_Winter'] = 1
        features['Season_Summer'] = 0
        features['Season_Monsoon'] = 0
        features['Season_Post-Monsoon'] = 0
    elif month in [3, 4, 5]:
        features['Season_Winter'] = 0
        features['Season_Summer'] = 1
        features['Season_Monsoon'] = 0
        features['Season_Post-Monsoon'] = 0
    elif month in [6, 7, 8, 9]:
        features['Season_Winter'] = 0
        features['Season_Summer'] = 0
        features['Season_Monsoon'] = 1
        features['Season_Post-Monsoon'] = 0
    else:
        features['Season_Winter'] = 0
        features['Season_Summer'] = 0
        features['Season_Monsoon'] = 0
        features['Season_Post-Monsoon'] = 1
    
    # City one-hot
    all_cities = ['Ahmedabad', 'Aizawl', 'Amaravati', 'Amritsar', 'Bengaluru',
                  'Bhopal', 'Brajrajnagar', 'Chandigarh', 'Chennai', 'Coimbatore',
                  'Delhi', 'Ernakulam', 'Gurugram', 'Guwahati', 'Hyderabad',
                  'Jaipur', 'Jorapokhar', 'Kochi', 'Kolkata', 'Lucknow',
                  'Mumbai', 'Patna', 'Shillong', 'Talcher', 'Thiruvananthapuram',
                  'Visakhapatnam']
    
    for c in all_cities:
        features[f'City_{c}'] = 1 if c == city else 0
    
    return features

def predict_aqi(pollutants, city="Delhi", current_time=None):
    """
    Predict AQI using trained XGBoost model
    
    Args:
        pollutants: dict with pollutant values
        city: city name
        current_time: datetime object (default: now)
    
    Returns:
        predicted_aqi: float
    """
    if current_time is None:
        current_time = datetime.now()
    
    # Load model
    model, scaler, feature_names = load_model()
    
    if model is None:
        # Fallback to simple calculation
        return calculate_fallback_aqi(pollutants)
    
    try:
        # Prepare features
        features_dict = prepare_features(pollutants, city, current_time)
        
        # Create dataframe with correct feature order
        features_df = pd.DataFrame([[features_dict.get(f, 0) for f in feature_names]], 
                                  columns=feature_names)
        
        # Scale features
        features_scaled = scaler.transform(features_df)
        
        # Predict
        prediction = model.predict(features_scaled)[0]
        
        return max(0, round(prediction, 1))  # Ensure non-negative and round to 1 decimal
        
    except Exception as e:
        print(f"Warning: Prediction error: {e}")
        return calculate_fallback_aqi(pollutants)

def calculate_fallback_aqi(pollutants):
    """Simple fallback AQI calculation"""
    pm25 = pollutants.get('pm2_5', 0)
    pm10 = pollutants.get('pm10', 0)
    
    # Simple weighted average based on EPA formula
    if pm25 <= 12:
        aqi = 50 * pm25 / 12
    elif pm25 <= 35.4:
        aqi = 50 + (pm25 - 12) * 50 / 23.4
    else:
        aqi = 100 + (pm25 - 35.4) * 100 / 165.1
    
    return round(max(0, min(500, aqi)), 1)

# For testing
if __name__ == "__main__":
    # Test with sample data
    test_pollutants = {
        'pm2_5': 45.6,
        'pm10': 78.2,
        'no2': 23.1,
        'co': 1.2,
        'o3': 34.7,
        'so2': 12.4
    }
    
    # Test for different cities
    test_cities = ['Delhi', 'Mumbai', 'Chennai', 'Kolkata', 'Bangalore']
    
    print("\\n🔮 Testing AQI Predictions for different cities:")
    print("-" * 50)
    for city in test_cities:
        aqi = predict_aqi(test_pollutants, city)
        print(f"{city:12} → Predicted AQI: {aqi}")
'''

# Write the new file with UTF-8 encoding
with open('predict_aqi_simple.py', 'w', encoding='utf-8') as f:
    f.write(new_predict_code)

print("✅ Updated predict_aqi_simple.py created successfully!")
print("🎉 Your GUI will now use the model trained on 26 cities!")

# Also create a simple test script
test_code = '''"""
Quick test for new AQI prediction function
Run: python test_new_model.py
"""

from predict_aqi_simple import predict_aqi
from datetime import datetime

# Test data
test_pollutants = {
    'pm2_5': 45.6,
    'pm10': 78.2,
    'no2': 23.1,
    'co': 1.2,
    'o3': 34.7,
    'so2': 12.4
}

# Test all cities
cities = ['Delhi', 'Mumbai', 'Chennai', 'Kolkata', 'Bangalore', 
          'Hyderabad', 'Ahmedabad', 'Pune', 'Lucknow']

print("\\n" + "="*50)
print("🔮 TESTING NEW AQI MODEL")
print("="*50)

for city in cities:
    aqi = predict_aqi(test_pollutants, city)
    print(f"{city:15} → AQI: {aqi}")

# Determine category
def get_category(aqi):
    if aqi <= 50: return "Good"
    elif aqi <= 100: return "Satisfactory"
    elif aqi <= 200: return "Moderate"
    elif aqi <= 300: return "Poor"
    elif aqi <= 400: return "Very Poor"
    else: return "Severe"

print("\\n" + "="*50)
print("✅ Test complete!")
'''

with open('test_new_model.py', 'w', encoding='utf-8') as f:
    f.write(test_code)

print("✅ Created test_new_model.py for quick testing")
print("\\n📝 Run 'python test_new_model.py' to test the model!")