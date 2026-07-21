"""
Configuration file for AQI Prediction Project
Handles API keys and environment variables
"""

import os
from dotenv import load_dotenv
import sys

# Get the base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load environment variables - try multiple methods
print("=" * 50)
print("🔧 CONFIG.PY DEBUG INFORMATION")
print("=" * 50)

# Method 1: Load from explicit .env path
env_path = os.path.join(BASE_DIR, '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)
    print(f"✅ Loaded .env from: {env_path}")
else:
    print(f"⚠️ No .env file found at: {env_path}")
    # Method 2: Try default loading
    load_dotenv()
    print("✅ Attempted default .env loading")

# Get API key
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')

# Debug information
print(f"📁 Current working directory: {os.getcwd()}")
print(f"📁 Script directory: {BASE_DIR}")
print(f"📁 Files in directory: {[f for f in os.listdir(BASE_DIR) if not f.startswith('.')][:10]}...")

# Check environment variables
all_env_keys = list(os.environ.keys())
api_keys_found = [k for k in all_env_keys if 'API' in k.upper() or 'KEY' in k.upper()]
print(f"🔑 Environment variables with 'API' or 'KEY': {api_keys_found}")

if OPENWEATHER_API_KEY:
    print(f"✅ OPENWEATHER_API_KEY found!")
    print(f"   Length: {len(OPENWEATHER_API_KEY)} characters")
    print(f"   Starts with: {OPENWEATHER_API_KEY[:5]}...")
    print(f"   Ends with: ...{OPENWEATHER_API_KEY[-5:]}")
else:
    print("❌ OPENWEATHER_API_KEY NOT FOUND in environment!")
    print("   Check:")
    print("   - Local: Is .env file present?")
    print("   - Render: Is environment variable set in dashboard?")

print("=" * 50)

# City coordinates for major Indian cities
CITY_COORDINATES = {
    "Delhi": {"lat": 28.6139, "lon": 77.2090},
    "Mumbai": {"lat": 19.0760, "lon": 72.8777},
    "Chennai": {"lat": 13.0827, "lon": 80.2707},
    "Kolkata": {"lat": 22.5726, "lon": 88.3639},
    "Bangalore": {"lat": 12.9716, "lon": 77.5946},
    "Hyderabad": {"lat": 17.3850, "lon": 78.4867},
    "Pune": {"lat": 18.5204, "lon": 73.8567},
    "Ahmedabad": {"lat": 23.0225, "lon": 72.5714},
    "Jaipur": {"lat": 26.9124, "lon": 75.7873},
    "Lucknow": {"lat": 26.8467, "lon": 80.9462}
}

# API Endpoints
AIR_POLLUTION_URL = "http://api.openweathermap.org/data/2.5/air_pollution"
WEATHER_URL = "http://api.openweathermap.org/data/2.5/weather"

# Default city (Delhi)
DEFAULT_CITY = "Delhi"
DEFAULT_COORDS = CITY_COORDINATES[DEFAULT_CITY]

# Export the API key
__all__ = ['OPENWEATHER_API_KEY', 'CITY_COORDINATES', 'AIR_POLLUTION_URL', 
           'WEATHER_URL', 'DEFAULT_CITY', 'DEFAULT_COORDS']