"""
Step 7: Future Prediction (24-Hour AQI Forecast)
Run: python 07_future_prediction.py
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import joblib
import os
import plotly.graph_objects as go
from predict_aqi_simple import predict_aqi

class AQIForecaster:
    """24-Hour AQI Forecast Generator"""
    
    def __init__(self):
        """Initialize the forecaster"""
        self.model_path = os.path.join('models', 'xgboost_aqi_model.pkl')
        self.scaler_path = os.path.join('models', 'scaler.pkl')
        
    def generate_hourly_pattern(self, current_aqi, hour):
        """Generate hourly variation pattern based on time of day"""
        
        # Typical hourly patterns (based on real data analysis)
        hourly_factors = {
            0: 0.85,   # 12 AM - Low
            1: 0.80,   # 1 AM - Lowest
            2: 0.78,   # 2 AM
            3: 0.75,   # 3 AM
            4: 0.77,   # 4 AM
            5: 0.85,   # 5 AM
            6: 0.95,   # 6 AM - Morning rise
            7: 1.05,   # 7 AM - Rush hour
            8: 1.15,   # 8 AM - Peak morning
            9: 1.12,   # 9 AM
            10: 1.08,  # 10 AM
            11: 1.05,  # 11 AM
            12: 1.02,  # 12 PM
            13: 1.00,  # 1 PM - Baseline
            14: 1.02,  # 2 PM
            15: 1.05,  # 3 PM
            16: 1.08,  # 4 PM
            17: 1.15,  # 5 PM - Evening rush
            18: 1.20,  # 6 PM - Peak evening
            19: 1.18,  # 7 PM
            20: 1.12,  # 8 PM
            21: 1.05,  # 9 PM
            22: 0.95,  # 10 PM
            23: 0.90,  # 11 PM
        }
        
        return current_aqi * hourly_factors.get(hour, 1.0)
    
    def apply_weather_factor(self, aqi, hour, weather_condition="normal"):
        """Apply weather-based adjustments"""
        
        weather_factors = {
            "clear": 0.95,      # Clear weather - better dispersion
            "normal": 1.0,      # Normal conditions
            "fog": 1.15,        # Fog - traps pollutants
            "rain": 0.80,       # Rain - cleans air
            "windy": 0.90,      # Windy - disperses pollutants
            "inversion": 1.25,  # Temperature inversion - traps pollution
        }
        
        # Summer vs Winter adjustment
        month = datetime.now().month
        if month in [11, 12, 1, 2]:  # Winter (Nov-Feb)
            seasonal_factor = 1.20  # 20% higher in winter
        elif month in [3, 4, 5]:     # Summer (Mar-May)
            seasonal_factor = 1.10  # 10% higher in summer
        elif month in [6, 7, 8, 9]:  # Monsoon (Jun-Sep)
            seasonal_factor = 0.85  # 15% lower in monsoon
        else:                         # Post-monsoon (Oct)
            seasonal_factor = 1.05
            
        return aqi * weather_factors.get(weather_condition, 1.0) * seasonal_factor
    
    def predict_24hour(self, current_pollutants, city, current_time=None):
        """
        Generate 24-hour AQI forecast
        
        Args:
            current_pollutants: dict with current pollutant values
            city: city name
            current_time: current datetime
            
        Returns:
            DataFrame with hourly forecasts
        """
        if current_time is None:
            current_time = datetime.now()
        
        # Get current AQI using your model
        current_aqi = predict_aqi(current_pollutants, city, current_time)
        
        forecasts = []
        
        # Generate forecast for next 24 hours
        for hour_offset in range(1, 25):
            forecast_time = current_time + timedelta(hours=hour_offset)
            hour = forecast_time.hour
            day_offset = forecast_time.day - current_time.day
            
            # Base prediction from hourly pattern
            base_aqi = self.generate_hourly_pattern(current_aqi, hour)
            
            # Apply weather factors (simplified for demo)
            if 5 <= hour <= 9:  # Morning rush
                weather = "normal"
            elif 17 <= hour <= 21:  # Evening rush
                weather = "normal"
            elif hour <= 4:  # Late night
                weather = "clear"
            else:
                weather = "normal"
            
            # Apply weather and seasonal factors
            final_aqi = self.apply_weather_factor(base_aqi, hour, weather)
            
            # Add some random variation (±5%)
            variation = np.random.uniform(0.95, 1.05)
            final_aqi = final_aqi * variation
            
            forecasts.append({
                'hour': forecast_time.strftime('%I %p'),
                'datetime': forecast_time,
                'aqi': round(final_aqi, 1),
                'hour_offset': hour_offset
            })
        
        return pd.DataFrame(forecasts)
    
    def get_peak_hours(self, forecast_df):
        """Identify peak pollution hours"""
        peak = forecast_df.loc[forecast_df['aqi'].idxmax()]
        return peak['hour'], peak['aqi']
    
    def get_best_hours(self, forecast_df):
        """Identify best (lowest AQI) hours"""
        best = forecast_df.loc[forecast_df['aqi'].idxmin()]
        return best['hour'], best['aqi']

def create_forecast_chart(forecast_df, city):
    """Create interactive forecast chart"""
    
    # Color based on AQI
    colors = []
    for aqi in forecast_df['aqi']:
        if aqi <= 50:
            colors.append('green')
        elif aqi <= 100:
            colors.append('yellow')
        elif aqi <= 150:
            colors.append('orange')
        elif aqi <= 200:
            colors.append('red')
        elif aqi <= 300:
            colors.append('purple')
        else:
            colors.append('maroon')
    
    fig = go.Figure()
    
    # Add bar chart
    fig.add_trace(go.Bar(
        x=forecast_df['hour'],
        y=forecast_df['aqi'],
        marker_color=colors,
        text=forecast_df['aqi'].round(1),
        textposition='outside',
        name='AQI'
    ))
    
    # Add threshold lines
    fig.add_hline(y=50, line_dash="dash", line_color="green", 
                  annotation_text="Good", annotation_position="left")
    fig.add_hline(y=100, line_dash="dash", line_color="orange", 
                  annotation_text="Moderate", annotation_position="left")
    fig.add_hline(y=150, line_dash="dash", line_color="red", 
                  annotation_text="Unhealthy", annotation_position="left")
    
    fig.update_layout(
        title=f"24-Hour AQI Forecast for {city}",
        xaxis_title="Time",
        yaxis_title="AQI",
        yaxis_range=[0, max(300, forecast_df['aqi'].max() + 50)],
        height=500,
        showlegend=False,
        hovermode='x unified'
    )
    
    return fig

# Test function
if __name__ == "__main__":
    print("=" * 60)
    print("🔮 24-HOUR AQI FORECAST TEST")
    print("=" * 60)
    
    # Test data
    test_pollutants = {
        'pm2_5': 45.6,
        'pm10': 78.2,
        'no2': 23.1,
        'co': 1.2,
        'o3': 34.7,
        'so2': 12.4
    }
    
    # Create forecaster
    forecaster = AQIForecaster()
    
    # Test for different cities
    test_cities = ['Delhi', 'Mumbai', 'Chennai', 'Bangalore']
    
    for city in test_cities:
        print(f"\n📊 {city} 24-Hour Forecast:")
        print("-" * 40)
        
        # Generate forecast
        forecast = forecaster.predict_24hour(test_pollutants, city)
        
        # Show key hours
        peak_hour, peak_aqi = forecaster.get_peak_hours(forecast)
        best_hour, best_aqi = forecaster.get_best_hours(forecast)
        
        print(f"Current AQI: {forecast.iloc[0]['aqi']}")
        print(f"Peak: {peak_hour} - AQI: {peak_aqi}")
        print(f"Best: {best_hour} - AQI: {best_aqi}")
        
        # Show first few hours
        print("\nNext 6 hours:")
        for _, row in forecast.head(6).iterrows():
            print(f"  {row['hour']}: {row['aqi']}")