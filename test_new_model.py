"""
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

print("\n" + "="*50)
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

print("\n" + "="*50)
print("✅ Test complete!")
