"""
API Integration Module - Free APIs for AQI Prediction
Integrates: OpenWeatherMap, WAQI, OpenStreetMap, Holiday Calendar
"""

import requests
import holidays
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
import numpy as np

# ============================================
# API CONFIGURATION
# ============================================
WAQI_TOKEN = "4d3d65b45c3cb9ce071a9164d95ee10f8397d76c"
OPENWEATHER_API_KEY = None  # Will be loaded from config

# ============================================
# WAQI API (Real AQI Data)
# ============================================
def get_waqi_aqi(city: str) -> Optional[Dict]:
    """Fetch real-time AQI from WAQI API"""
    url = f"https://api.waqi.info/feed/{city}/?token={WAQI_TOKEN}"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        if data['status'] == 'ok':
            return {
                'aqi': data['data']['aqi'],
                'pm25': data['data'].get('iaqi', {}).get('pm25', {}).get('v'),
                'pm10': data['data'].get('iaqi', {}).get('pm10', {}).get('v'),
                'no2': data['data'].get('iaqi', {}).get('no2', {}).get('v'),
                'o3': data['data'].get('iaqi', {}).get('o3', {}).get('v'),
                'timestamp': data['data']['time']['s']
            }
    except Exception as e:
        print(f"WAQI Error: {e}")
    return None


# ============================================
# OPENWEATHERMAP API
# ============================================
def get_weather_data(lat: float, lon: float, api_key: str) -> Optional[Dict]:
    """Fetch weather data from OpenWeatherMap"""
    url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return {
                'temp': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'pressure': data['main']['pressure'],
                'wind_speed': data['wind']['speed'],
                'wind_deg': data['wind'].get('deg', 0),
                'clouds': data['clouds']['all'],
                'weather': data['weather'][0]['main'],
                'description': data['weather'][0]['description']
            }
    except Exception as e:
        print(f"Weather API Error: {e}")
    return None


def get_air_pollution_data(lat: float, lon: float, api_key: str) -> Optional[Dict]:
    """Fetch air pollution data from OpenWeatherMap"""
    url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={api_key}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            components = data['list'][0]['components']
            return {
                'pm2_5': components.get('pm2_5', 0),
                'pm10': components.get('pm10', 0),
                'no2': components.get('no2', 0),
                'so2': components.get('so2', 0),
                'co': components.get('co', 0),
                'o3': components.get('o3', 0),
                'nh3': components.get('nh3', 0)
            }
    except Exception as e:
        print(f"Air Pollution API Error: {e}")
    return None


# ============================================
# HOLIDAY CALENDAR
# ============================================
def get_holiday_info(date: datetime = None) -> Dict:
    """Get Indian holiday information"""
    if date is None:
        date = datetime.now()
    
    india_holidays = holidays.India(years=date.year)
    
    is_holiday = date.date() in india_holidays
    holiday_name = india_holidays.get(date.date(), "")
    
    # Check upcoming holidays (next 7 days)
    upcoming = []
    for i in range(1, 8):
        future_date = date + timedelta(days=i)
        if future_date.date() in india_holidays:
            upcoming.append({
                'date': future_date.date(),
                'name': india_holidays[future_date.date()],
                'days_away': i
            })
    
    return {
        'is_holiday': is_holiday,
        'holiday_name': holiday_name,
        'upcoming_holidays': upcoming,
        'is_weekend': date.weekday() >= 5
    }


# ============================================
# GEOCODING (OpenStreetMap Nominatim)
# ============================================
def geocode_location(location: str) -> Optional[Tuple[float, float]]:
    """Get coordinates from location name using OpenStreetMap"""
    url = f"https://nominatim.openstreetmap.org/search?q={location}&format=json&limit=1"
    headers = {'User-Agent': 'AQI-Prediction-App/1.0'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data:
                return float(data[0]['lat']), float(data[0]['lon'])
    except Exception as e:
        print(f"Geocoding Error: {e}")
    return None


def reverse_geocode(lat: float, lon: float) -> Optional[str]:
    """Get location name from coordinates"""
    url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
    headers = {'User-Agent': 'AQI-Prediction-App/1.0'}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get('display_name', '')
    except Exception as e:
        print(f"Reverse Geocoding Error: {e}")
    return None


# ============================================
# TRAFFIC SIMULATION (Google Traffic Alternative)
# ============================================
def estimate_traffic_factor(hour: int, is_weekend: bool, is_holiday: bool) -> float:
    """
    Estimate traffic factor based on time and day
    Returns multiplier (1.0 = normal, >1.0 = high traffic)
    """
    # Base traffic by hour
    traffic_pattern = {
        0: 0.3, 1: 0.2, 2: 0.2, 3: 0.2, 4: 0.3, 5: 0.5,
        6: 0.7, 7: 1.2, 8: 1.5, 9: 1.4, 10: 1.1, 11: 1.0,
        12: 1.0, 13: 1.0, 14: 1.1, 15: 1.2, 16: 1.3, 17: 1.5,
        18: 1.6, 19: 1.4, 20: 1.2, 21: 1.0, 22: 0.7, 23: 0.5
    }
    
    base_traffic = traffic_pattern.get(hour, 1.0)
    
    # Reduce traffic on weekends/holidays
    if is_weekend or is_holiday:
        base_traffic *= 0.6
    
    return base_traffic


# ============================================
# COMBINED DATA FETCHER
# ============================================
def fetch_all_data(city: str, lat: float, lon: float, api_key: str) -> Dict:
    """Fetch all available data from free APIs"""
    
    result = {
        'timestamp': datetime.now().isoformat(),
        'city': city,
        'coordinates': {'lat': lat, 'lon': lon}
    }
    
    # WAQI Data
    waqi_data = get_waqi_aqi(city.lower())
    if waqi_data:
        result['waqi'] = waqi_data
    
    # Weather Data
    weather_data = get_weather_data(lat, lon, api_key)
    if weather_data:
        result['weather'] = weather_data
    
    # Air Pollution Data
    pollution_data = get_air_pollution_data(lat, lon, api_key)
    if pollution_data:
        result['pollution'] = pollution_data
    
    # Holiday Info
    holiday_info = get_holiday_info()
    result['holiday'] = holiday_info
    
    # Traffic Estimate
    current_hour = datetime.now().hour
    traffic_factor = estimate_traffic_factor(
        current_hour,
        holiday_info['is_weekend'],
        holiday_info['is_holiday']
    )
    result['traffic_factor'] = traffic_factor
    
    return result
