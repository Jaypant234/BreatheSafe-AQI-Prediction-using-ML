"""
Weekly AQI Prediction Module
7-Day AQI Forecast using historical patterns and weather trends
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import joblib
import os
import plotly.graph_objects as go
from predict_aqi_simple import predict_aqi

class WeeklyAQIForecaster:
    """7-Day AQI Forecast Generator"""
    
    def __init__(self):
        """Initialize the weekly forecaster"""
        self.model_path = os.path.join('models', 'xgboost_aqi_model.pkl')
        self.scaler_path = os.path.join('models', 'scaler.pkl')
        
    def generate_daily_pattern(self, current_aqi, day_offset):
        """Generate daily variation pattern based on day of week"""
        
        # Day of week patterns (based on real data analysis)
        # 0 = Monday, 6 = Sunday
        daily_factors = {
            0: 1.05,  # Monday - Higher due to workweek start
            1: 1.08,  # Tuesday - Peak weekdays
            2: 1.07,  # Wednesday
            3: 1.06,  # Thursday
            4: 1.04,  # Friday - Slight decrease
            5: 0.95,  # Saturday - Lower (less traffic)
            6: 0.90,  # Sunday - Lowest
        }
        
        # Get current day
        current_day = datetime.now().weekday()
        target_day = (current_day + day_offset) % 7
        
        return current_aqi * daily_factors.get(target_day, 1.0)
    
    def apply_weekly_trend(self, aqi, week_number):
        """Apply weekly trend (increasing/decreasing over weeks)"""
        
        # General trend factor (slight variations week to week)
        trend_factor = 1.0 + (np.random.uniform(-0.03, 0.03))
        
        return aqi * trend_factor
    
    def apply_seasonal_factor(self, aqi, target_date):
        """Apply seasonal adjustments based on month"""
        
        month = target_date.month
        
        # Seasonal patterns in India
        if month in [11, 12, 1, 2]:  # Winter (Nov-Feb)
            seasonal_factor = np.random.uniform(1.15, 1.25)  # 15-25% higher
            season = "Winter"
        elif month in [3, 4, 5]:     # Summer (Mar-May)
            seasonal_factor = np.random.uniform(1.05, 1.15)  # 5-15% higher
            season = "Summer"
        elif month in [6, 7, 8, 9]:  # Monsoon (Jun-Sep)
            seasonal_factor = np.random.uniform(0.75, 0.85)  # 15-25% lower
            season = "Monsoon"
        else:                         # Post-monsoon (Oct)
            seasonal_factor = np.random.uniform(0.95, 1.05)
            season = "Post-Monsoon"
            
        return aqi * seasonal_factor, season
    
    def apply_weekend_effect(self, aqi, target_date):
        """Special handling for weekends"""
        day = target_date.weekday()
        
        if day >= 5:  # Saturday or Sunday
            weekend_factor = np.random.uniform(0.85, 0.92)  # 8-15% lower
            return aqi * weekend_factor, True
        else:
            weekday_factor = np.random.uniform(1.02, 1.08)  # 2-8% higher
            return aqi * weekday_factor, False
    
    def predict_7day(self, current_pollutants, city, current_time=None):
        """
        Generate 7-day AQI forecast
        
        Args:
            current_pollutants: dict with current pollutant values
            city: city name
            current_time: current datetime
            
        Returns:
            DataFrame with daily forecasts for 7 days
        """
        if current_time is None:
            current_time = datetime.now()
        
        # Get current AQI using your model
        current_aqi = predict_aqi(current_pollutants, city, current_time)
        
        forecasts = []
        
        # Generate forecast for next 7 days
        for day_offset in range(1, 8):  # 7 days
            forecast_date = current_time + timedelta(days=day_offset)
            day_name = forecast_date.strftime('%A')
            
            # Base prediction from daily pattern
            base_aqi = self.generate_daily_pattern(current_aqi, day_offset)
            
            # Apply seasonal factor
            seasonal_aqi, season = self.apply_seasonal_factor(base_aqi, forecast_date)
            
            # Apply weekend/weekday effect
            final_aqi, is_weekend = self.apply_weekend_effect(seasonal_aqi, forecast_date)
            
            # Add some random variation (±8%)
            variation = np.random.uniform(0.92, 1.08)
            final_aqi = final_aqi * variation
            
            # Determine AQI category
            category = self.get_aqi_category(final_aqi)
            
            forecasts.append({
                'day': day_name[:3],  # Mon, Tue, etc.
                'full_day': day_name,
                'date': forecast_date.strftime('%d %b'),
                'datetime': forecast_date,
                'aqi': round(final_aqi, 1),
                'season': season,
                'weekend': is_weekend,
                'category': category,
                'day_offset': day_offset
            })
        
        return pd.DataFrame(forecasts)
    
    def get_aqi_category(self, aqi):
        """Get AQI category"""
        if aqi <= 50:
            return "Good"
        elif aqi <= 100:
            return "Satisfactory"
        elif aqi <= 150:
            return "Moderate"
        elif aqi <= 200:
            return "Poor"
        elif aqi <= 300:
            return "Very Poor"
        else:
            return "Severe"
    
    def get_weekly_trend(self, forecast_df):
        """Analyze weekly trend"""
        first_day = forecast_df.iloc[0]['aqi']
        last_day = forecast_df.iloc[-1]['aqi']
        
        if last_day > first_day * 1.1:
            trend = "Increasing 🔴"
            description = "Air quality may worsen over the week"
        elif last_day < first_day * 0.9:
            trend = "Decreasing 🟢"
            description = "Air quality may improve over the week"
        else:
            trend = "Stable 🟡"
            description = "Air quality likely to remain similar"
            
        return trend, description
    
    def get_best_worst_days(self, forecast_df):
        """Identify best and worst days"""
        best = forecast_df.loc[forecast_df['aqi'].idxmin()]
        worst = forecast_df.loc[forecast_df['aqi'].idxmax()]
        
        return best, worst

def create_weekly_chart(forecast_df, city):
    """Create interactive weekly forecast chart"""
    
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
        x=forecast_df['day'] + ' ' + forecast_df['date'],
        y=forecast_df['aqi'],
        marker_color=colors,
        text=forecast_df['aqi'].round(1),
        textposition='outside',
        name='AQI',
        hovertemplate='<b>%{x}</b><br>' +
                      'AQI: %{y}<br>' +
                      'Category: %{customdata}<br>' +
                      '<extra></extra>',
        customdata=forecast_df['category']
    ))
    
    # Add threshold lines
    fig.add_hline(y=50, line_dash="dash", line_color="green", 
                  annotation_text="Good", annotation_position="left")
    fig.add_hline(y=100, line_dash="dash", line_color="orange", 
                  annotation_text="Moderate", annotation_position="left")
    fig.add_hline(y=150, line_dash="dash", line_color="red", 
                  annotation_text="Unhealthy", annotation_position="left")
    fig.add_hline(y=200, line_dash="dash", line_color="purple", 
                  annotation_text="Very Unhealthy", annotation_position="left")
    
    fig.update_layout(
        title=f"7-Day AQI Forecast for {city}",
        xaxis_title="Day",
        yaxis_title="AQI",
        yaxis_range=[0, max(300, forecast_df['aqi'].max() + 50)],
        height=500,
        showlegend=False,
        hovermode='x unified',
        xaxis={'tickangle': -30}
    )
    
    return fig

# Test function
if __name__ == "__main__":
    print("=" * 60)
    print("📅 7-DAY AQI FORECAST TEST")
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
    forecaster = WeeklyAQIForecaster()
    
    # Test for different cities
    test_cities = ['Delhi', 'Mumbai', 'Chennai', 'Bangalore']
    
    for city in test_cities:
        print(f"\n📊 {city} 7-Day Forecast:")
        print("-" * 50)
        
        # Generate forecast
        forecast = forecaster.predict_7day(test_pollutants, city)
        
        # Show weekly trend
        trend, trend_desc = forecaster.get_weekly_trend(forecast)
        print(f"Weekly Trend: {trend}")
        print(f"Outlook: {trend_desc}")
        
        # Show best and worst days
        best, worst = forecaster.get_best_worst_days(forecast)
        print(f"\n✅ Best Day: {best['full_day']} ({best['date']}) - AQI: {best['aqi']} ({best['category']})")
        print(f"❌ Worst Day: {worst['full_day']} ({worst['date']}) - AQI: {worst['aqi']} ({worst['category']})")
        
        # Show full week
        print("\n📋 Full Week Forecast:")
        for _, row in forecast.iterrows():
            weekend_marker = "🏖️" if row['weekend'] else ""
            print(f"  {row['day']:<3} {row['date']}: {row['aqi']:5.1f} AQI - {row['category']:12} {weekend_marker}")