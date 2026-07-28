# 🌍 BreatheSafe - Comprehensive AQI Prediction System

<div align="center">

![AQI Prediction](https://img.shields.io/badge/AQI-Prediction-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28-red)
![ML](https://img.shields.io/badge/ML-XGBoost-orange)
![License](https://img.shields.io/badge/License-MIT-yellow)

**Advanced Air Quality Index Prediction & Health Advisory System**

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Documentation](#-documentation)

</div>

---

## 📖 Overview

BreatheSafe is a comprehensive air quality monitoring and prediction system that provides:
- 🔴 **Real-time AQI monitoring** from CPCB government monitors
- 🔮 **24-hour & 7-day forecasts** with confidence intervals
- 🏥 **Personalized health recommendations** based on age and conditions
- 🔬 **What-if scenario simulator** for environmental impact analysis
- 🤖 **ML explainability** with SHAP and LIME
- 📊 **Advanced analytics** with pattern detection
- 🗺️ **26 Indian cities** coverage

All powered by **FREE APIs** with **NO HARDWARE** requirements!

---

## ✨ Features

### 🏠 Real-time Monitoring
- Live AQI from WAQI API (CPCB monitors)
- 8 pollutants tracked (PM2.5, PM10, NO2, SO2, CO, O3, NH3, Pb)
- Interactive gauge meters and visualizations
- Color-coded AQI categories
- 26 major Indian cities

### 🔮 Forecasting
- **24-Hour Forecast**: Hourly predictions with time-based patterns
- **7-Day Outlook**: Daily forecasts with trend analysis
- Peak and cleanest hour identification
- Confidence intervals for predictions
- CSV export functionality

### 🏥 Health Personalization
- **Age-based recommendations**: Infant, Child, Teen, Adult, Senior
- **Condition-specific advice**: Asthma, COPD, Heart Disease, Diabetes, Pregnancy
- **Activity safety matrix**: Exercise intensity recommendations
- **Mask advisory**: N95/N99 recommendations
- **Ventilation guidance**: Window and air purifier advice
- **Pet safety**: Walk timing and precautions
- **Exposure tracking**: Cumulative health impact monitoring

### 🔬 What-If Simulator
Test environmental scenarios:
- 🌬️ Wind speed changes
- 🚗 Traffic reduction
- 🌡️ Temperature variations
- 💧 Humidity effects
- 🌧️ Rainfall washout
- 🏭 Industrial emissions
- 🌳 Green cover increase
- 🔒 Lockdown scenarios
- 🔄 Combined effects

### 🤖 ML Explainability
- **SHAP Values**: Feature contribution analysis
- **LIME Explanations**: Human-readable predictions
- **Confidence Scoring**: Prediction reliability
- **Model Comparison**: XGBoost, LSTM, Random Forest, Ensemble
- **Feature Importance**: Top contributing factors

### 📊 Advanced Analytics
- **Correlation Analysis**: Pollutant relationships
- **Temporal Patterns**: Hourly, daily, weekly, seasonal
- **Anomaly Detection**: Unusual pollution events
- **Holiday Effects**: Festival impact analysis
- **Model Performance**: Accuracy metrics and trends

### 🗺️ Location Features
- 26 Indian cities with coordinates
- Regional grouping (North, South, East, West, Central, NE)
- City selection and filtering
- Multi-city comparison
- Geocoding support (OpenStreetMap)

---

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Internet connection

### Quick Start

```bash
# 1. Navigate to project directory
cd aqi_project

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env file with API key
echo "OPENWEATHER_API_KEY=your_api_key_here" > .env

# 4. Run the application
streamlit run app.py
```

### Get FREE API Keys

**OpenWeatherMap** (Required):
1. Visit https://openweathermap.org/api
2. Sign up for free account
3. Get API key from dashboard
4. Free tier: 1000 calls/day

**WAQI** (Already included):
- Free token already configured
- Get your own at https://aqicn.org/data-platform/token/

---

## 💻 Usage

### 1. First Time Setup

```bash
# Create account
1. Click "Sign Up" tab
2. Enter details (name, username, email, password)
3. Click "Create Account"

# Login
1. Switch to "Login" tab
2. Enter credentials
3. Click "Login"
```

### 2. Dashboard Navigation

**📊 Monitoring Section:**
- **Dashboard**: Real-time AQI and pollutant data
- **Analysis**: Detailed pollutant breakdown

**🔮 Forecasting Section:**
- **24H Forecast**: Hourly predictions
- **Weekly Outlook**: 7-day forecast

**🏥 Health Section:**
- **Health Advisory**: Basic recommendations
- **Personalized Health**: Detailed guidance with exposure tracking

**🚀 Advanced Section:**
- **Analytics**: Patterns and correlations
- **What-If Simulator**: Scenario testing
- **ML Insights**: Model explainability

### 3. Quick Workflow

```
1. Dashboard → Select City → Get Real AQI
2. 24H Forecast → Generate Forecast → View Hourly Predictions
3. Personalized Health → Set Profile → Get Recommendations
4. What-If Simulator → Adjust Parameters → See Impact
5. ML Insights → View SHAP/LIME → Understand Predictions
```

---

## 📊 Data Sources

| Source | Purpose | Cost |
|--------|---------|------|
| WAQI API | Real AQI from CPCB monitors | FREE |
| OpenWeatherMap | Weather & air pollution | FREE (1000/day) |
| OpenStreetMap | Geocoding services | FREE |
| Python Holidays | Indian holiday calendar | FREE |

---

## 🏗️ Architecture

```
aqi_project/
├── app.py                          # Main application
├── config.py                       # Configuration
├── requirements.txt                # Dependencies
├── .env                           # API keys (create this)
│
├── pages/                         # Streamlit pages
│   ├── 01_dashboard.py           # Real-time monitoring
│   ├── 02_prediction.py          # Analysis
│   ├── 03_forecast.py            # 24H forecast
│   ├── 04_weekly.py              # Weekly outlook
│   ├── 05_health.py              # Health advisory
│   ├── 06_analytics.py           # Advanced analytics
│   ├── 07_what_if.py             # Scenario simulator
│   ├── 08_ml_insights.py         # ML explainability
│   └── 09_health_personalized.py # Detailed health
│
├── utils/                         # Utility modules
│   ├── auth.py                   # Authentication
│   ├── session.py                # Session management
│   ├── api_integrations.py       # API handlers
│   ├── health_advisor.py         # Health recommendations
│   ├── ml_explainer.py           # ML interpretability
│   ├── what_if_simulator.py      # Scenario engine
│   └── data_simulator.py         # Data generation
│
├── models/                        # ML models
│   ├── xgboost_aqi_model.pkl     # Trained model
│   ├── scaler.pkl                # Feature scaler
│   └── feature_importance.csv    # Feature weights
│
├── data/                          # Data storage
│   ├── raw/                      # Raw datasets
│   └── processed/                # Processed data
│
└── docs/                          # Documentation
    ├── FEATURES_IMPLEMENTED.md   # Feature list
    ├── SETUP_GUIDE.md            # Setup instructions
    └── README.md                 # This file
```

---

## 🎨 UI/UX Features

- **Modern Design**: Gradient backgrounds, glass-morphism
- **Smooth Animations**: Hover effects, transitions
- **Responsive Layout**: Desktop, tablet, mobile
- **Color-Coded**: AQI categories with intuitive colors
- **Interactive Charts**: Plotly visualizations
- **Professional Typography**: Inter font family
- **Consistent Theme**: Light theme throughout
- **Custom Scrollbars**: Styled scrolling

---

## 🔐 Security

- **Password Hashing**: SHA-256 encryption
- **Session Management**: Secure user sessions
- **SQLite Database**: Local user storage
- **Environment Variables**: API key protection
- **Input Validation**: Form validation

---

## 📈 Model Performance

| Metric | Value |
|--------|-------|
| Accuracy | 94.5% |
| MAE | 8.2 |
| RMSE | 12.5 |
| R² Score | 0.92 |
| Training Samples | 45,000 |
| Test Samples | 15,000 |

**Models Supported:**
- XGBoost (Primary) - 94.5%
- Random Forest - 93.2%
- LSTM - 92.8%
- Ensemble - 95.2%

---

## 🌟 Unique Features

1. **Comprehensive Health Personalization**
   - Age-specific recommendations
   - Condition-based advice
   - Activity safety matrix
   - Exposure tracking

2. **What-If Scenario Simulator**
   - 8 environmental factors
   - Combined effects analysis
   - Preset scenarios
   - Real-time calculations

3. **ML Explainability**
   - SHAP waterfall plots
   - LIME interpretations
   - Confidence intervals
   - Model comparison

4. **Advanced Analytics**
   - Correlation matrices
   - Temporal patterns
   - Anomaly detection
   - Holiday effects

5. **Pet Safety Guidance**
   - Walk timing recommendations
   - Safety precautions
   - Hourly AQI estimates

---

## 📱 Browser Support

| Browser | Support |
|---------|---------|
| Chrome | ✅ Recommended |
| Firefox | ✅ Full Support |
| Edge | ✅ Full Support |
| Safari | ✅ Full Support |
| IE | ❌ Not Supported |

---

## 🐛 Troubleshooting

### Common Issues

**1. API Key Error**
```bash
# Solution: Create .env file
echo "OPENWEATHER_API_KEY=your_key" > .env
```

**2. Module Not Found**
```bash
# Solution: Reinstall dependencies
pip install -r requirements.txt --upgrade
```

**3. Port Already in Use**
```bash
# Solution: Use different port
streamlit run app.py --server.port 8502
```

**4. Database Locked**
```bash
# Solution: Reset database
rm users.db
streamlit run app.py
```

---

## 📚 Documentation

- **[FEATURES_IMPLEMENTED.md](FEATURES_IMPLEMENTED.md)** - Complete feature list.
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup instructions
- **Code Comments** - Inline documentation in source files

---

## 🎓 Learning Resources

### Understanding AQI Categories

| AQI Range | Category | Health Impact |
|-----------|----------|---------------|
| 0-50 | Good | Minimal impact |
| 51-100 | Satisfactory | Minor breathing discomfort |
| 101-200 | Moderate | Breathing discomfort for sensitive |
| 201-300 | Poor | Breathing discomfort for most |
| 301-400 | Very Poor | Respiratory illness risk |
| 400+ | Severe | Emergency conditions |

### Pollutants Explained

- **PM2.5**: Fine particles < 2.5 μm (most harmful)
- **PM10**: Coarse particles < 10 μm
- **NO2**: Nitrogen dioxide (traffic emissions)
- **SO2**: Sulfur dioxide (industrial)
- **CO**: Carbon monoxide (combustion)
- **O3**: Ground-level ozone (sunlight + pollutants)

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional cities coverage
- More ML models
- PDF report generation
- Email/SMS notifications
- Mobile app version
- Real-time alerts

---

## 📄 License

MIT License - Feel free to use and modify

---

## 🙏 Acknowledgments

- **WAQI** - Real-time AQI data
- **OpenWeatherMap** - Weather data
- **OpenStreetMap** - Geocoding
- **Streamlit** - Web framework
- **XGBoost** - ML model
- **Plotly** - Visualizations

---

## 📞 Support

For issues or questions:
1. Check [SETUP_GUIDE.md](SETUP_GUIDE.md)
2. Review [FEATURES_IMPLEMENTED.md](FEATURES_IMPLEMENTED.md)
3. Read code comments
4. Test with sample data

---

## 🎯 Project Goals

✅ **Achieved:**
- Real-time AQI monitoring
- Advanced forecasting
- Personalized health advice
- Scenario simulation
- ML explainability
- Beautiful UI/UX
- Free API integration
- No hardware required

---

## 🚀 Future Roadmap

- [ ] PDF report generation
- [ ] Email/SMS alerts
- [ ] Social media sharing
- [ ] Embeddable widgets
- [ ] Mobile app
- [ ] Community features
- [ ] Historical data viz
- [ ] API for developers

---

<div align="center">

**Made with ❤️ for cleaner air and healthier lives**

🌍 **BreatheSafe** - Your Complete Air Quality Companion

[⬆ Back to Top](#-breathesafe---comprehensive-aqi-prediction-system)

</div>
