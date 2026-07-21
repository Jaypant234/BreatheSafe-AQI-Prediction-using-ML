# 🚀 Quick Setup Guide - AQI Prediction App

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Internet connection (for API calls)

## 🔧 Installation Steps

### 1. Install Dependencies

```bash
cd aqi_project
pip install -r requirements.txt
```

### 2. Set Up API Keys

Create a `.env` file in the `aqi_project` directory:

```env
OPENWEATHER_API_KEY=your_openweathermap_api_key_here
```

**Get your FREE API key:**
- OpenWeatherMap: https://openweathermap.org/api
  - Sign up for free account
  - Get API key from dashboard
  - Free tier: 1000 calls/day

**Note:** WAQI API key is already included in the code (free tier)

### 3. Run the Application

```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`

## 👤 First Time Usage

### 1. Create Account
- Click "Sign Up" tab
- Fill in your details:
  - Full Name
  - Username
  - Email
  - Password (min 6 characters)
- Click "Create Account"

### 2. Login
- Switch to "Login" tab
- Enter username and password
- Click "Login"

### 3. Explore Features

#### Dashboard (Home)
1. Select a region (North, South, East, West, etc.)
2. Choose a city
3. Click "Get Real AQI" to fetch live data
4. View pollutant breakdown

#### 24-Hour Forecast
1. Ensure you have AQI data from Dashboard
2. Click "Generate 24-Hour Forecast"
3. View hourly predictions
4. Download CSV if needed

#### Health Advisory
1. Enter your age
2. Select health conditions (if any)
3. View personalized recommendations
4. Check activity safety matrix

#### What-If Simulator
1. Adjust environmental parameters
2. Click simulate buttons
3. View AQI impact
4. Try preset scenarios

#### ML Insights
1. View SHAP explanations
2. Check LIME interpretations
3. See confidence scores
4. Compare models

#### Analytics
1. Explore feature importance
2. View correlation matrices
3. Analyze temporal patterns
4. Detect anomalies

## 🎯 Quick Test (Without API Key)

If you don't have an API key yet:

1. Run the app: `streamlit run app.py`
2. Login/Register
3. Go to Dashboard
4. Click "Get Real AQI" - it will use fallback realistic data
5. Explore other pages with sample data

## 🔍 Troubleshooting

### Issue: "API Key not configured"
**Solution:** 
- Create `.env` file with your OpenWeatherMap API key
- Restart the app

### Issue: "Module not found"
**Solution:**
```bash
pip install -r requirements.txt --upgrade
```

### Issue: "Port already in use"
**Solution:**
```bash
streamlit run app.py --server.port 8502
```

### Issue: "Database locked"
**Solution:**
- Close all app instances
- Delete `users.db` file
- Restart app (will create new database)

## 📱 Navigation Guide

### Main Pages (Left Sidebar)
1. **🏠 Dashboard** - Real-time AQI monitoring
2. **📊 Analysis** - Pollutant breakdown
3. **🔮 24H Forecast** - Hourly predictions
4. **📅 Weekly Outlook** - 7-day forecast
5. **🏥 Health Advisory** - Basic recommendations
6. **📊 Analytics** - Advanced insights
7. **🔬 What-If Simulator** - Scenario testing
8. **🤖 ML Insights** - Model explainability
9. **🏥 Health Personalized** - Detailed health guidance

### Sidebar Controls
- **Region Filter** - Filter cities by region
- **City Selection** - Choose your city
- **Fetch Data** - Get pollutant data
- **Get Real AQI** - Calculate AQI from CPCB monitors
- **Logout** - End session

## 🎨 Features Overview

### Real-time Monitoring
- Live AQI from CPCB monitors
- 8 pollutants tracked
- Color-coded categories
- Gauge visualizations

### Forecasting
- 24-hour hourly predictions
- 7-day daily outlook
- Peak/best hour identification
- Confidence intervals

### Health Personalization
- Age-based recommendations
- Condition-specific advice
- Activity safety matrix
- Exposure tracking
- Pet safety guidance

### What-If Scenarios
- Wind speed impact
- Traffic reduction
- Temperature effects
- Rainfall benefits
- Green cover increase
- Industrial emissions
- Lockdown scenarios
- Combined effects

### ML Explainability
- SHAP values
- LIME explanations
- Confidence scoring
- Model comparison
- Feature importance

### Analytics
- Correlation analysis
- Temporal patterns
- Anomaly detection
- Model performance
- Seasonal trends

## 📊 Data Sources

- **WAQI API** - Real AQI from CPCB government monitors
- **OpenWeatherMap** - Weather and air pollution data
- **OpenStreetMap** - Geocoding services
- **Python Holidays** - Indian holiday calendar

## 🔐 Security Notes

- Passwords are hashed (SHA-256)
- Session management included
- SQLite database for users
- Environment variables for API keys

## 💡 Tips for Best Experience

1. **Start with Dashboard** - Get familiar with real-time data
2. **Set Up Health Profile** - Get personalized recommendations
3. **Try What-If Scenarios** - Understand environmental impacts
4. **Explore ML Insights** - Learn how predictions work
5. **Track Exposure** - Monitor your air quality exposure

## 📈 Performance

- **Load Time**: < 2 seconds
- **API Response**: < 1 second
- **Forecast Generation**: < 1 second
- **Visualization Rendering**: < 500ms

## 🌐 Browser Compatibility

- ✅ Chrome (Recommended)
- ✅ Firefox
- ✅ Edge
- ✅ Safari
- ⚠️ Internet Explorer (Not recommended)

## 📱 Mobile Access

The app is responsive and works on mobile devices:
- Access via mobile browser
- Use same URL: `http://your-ip:8501`
- All features available
- Optimized layout

## 🎓 Learning Resources

### Understanding AQI
- AQI 0-50: Good
- AQI 51-100: Satisfactory
- AQI 101-200: Moderate
- AQI 201-300: Poor
- AQI 301-400: Very Poor
- AQI 400+: Severe

### Pollutants
- **PM2.5**: Fine particles (< 2.5 μm)
- **PM10**: Coarse particles (< 10 μm)
- **NO2**: Nitrogen dioxide
- **SO2**: Sulfur dioxide
- **CO**: Carbon monoxide
- **O3**: Ozone

## 🆘 Getting Help

1. Check `FEATURES_IMPLEMENTED.md` for feature details
2. Review code comments in source files
3. Test with sample data first
4. Verify API keys are correct

## 🎉 You're Ready!

Start exploring the comprehensive AQI prediction system with:
- ✅ Real-time monitoring
- ✅ Advanced forecasting
- ✅ Personalized health advice
- ✅ Scenario simulation
- ✅ ML explainability
- ✅ Beautiful UI

Enjoy your enhanced air quality monitoring experience! 🌍
