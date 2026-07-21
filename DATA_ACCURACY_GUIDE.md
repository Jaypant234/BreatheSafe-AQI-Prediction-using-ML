# AQI Data Accuracy & Reliability Guide

## 🎯 Overview

This guide explains how we ensure the most accurate and reliable live AQI data for your application.

## 📊 Data Sources

### Primary Sources
1. **WAQI (World Air Quality Index)** - Global network aggregating data from:
   - Government monitoring stations
   - Embassy air quality monitors
   - Citizen science sensors

2. **CPCB/SAFAR** - Official Indian government sources:
   - Central Pollution Control Board (CPCB)
   - System of Air Quality and Weather Forecasting (SAFAR)
   - Direct government-verified stations

### Data Source Priority
```
1. CPCB/SAFAR Official (98% confidence) - Government verified
2. WAQI Direct Station (95% confidence) - Specific station ID
3. WAQI Geo-location (85% confidence) - Nearest station by GPS
4. WAQI Search (70% confidence) - City name search
```

## ✅ Data Validation Process

### 1. Value Range Validation
- **AQI**: Must be between 1-500 (0 = offline, 999 = no data)
- **PM2.5**: 0-500 μg/m³
- **PM10**: 0-600 μg/m³
- **NO₂**: 0-400 μg/m³
- **SO₂**: 0-300 μg/m³
- **CO**: 0-50 mg/m³
- **O₃**: 0-400 μg/m³

### 2. Freshness Check
- Data must be less than 2 hours old
- Timestamps are validated against current time
- Stale data is flagged with warnings

### 3. Multi-Source Cross-Validation
When multiple sources are available:
- Calculate median AQI across all sources
- Measure standard deviation
- Flag if variance > 30 AQI points
- Select highest confidence source

### 4. Confidence Scoring (0-100%)
```
Score Breakdown:
- Valid AQI value: 40 points
- Pollutant data available: 30 points (5 points per pollutant)
- Fresh timestamp: 20 points
- Location data: 10 points
```

## 🔍 How to Interpret Data Quality

### Confidence Levels

#### ✅ High Confidence (80-100%)
- **Meaning**: Excellent data quality
- **Characteristics**:
  - Multiple pollutants measured
  - Recent timestamp (< 1 hour)
  - Government-verified source
  - Multiple sources agree
- **Action**: Trust this data completely

#### ⚠️ Medium Confidence (60-79%)
- **Meaning**: Good data, minor limitations
- **Characteristics**:
  - Some pollutants missing
  - Data 1-2 hours old
  - Single source only
- **Action**: Data is reliable but check for updates

#### ❌ Low Confidence (< 60%)
- **Meaning**: Limited data quality
- **Characteristics**:
  - Few pollutants available
  - Data > 2 hours old
  - High variance between sources
- **Action**: Use with caution, try another location

### Warning Messages

#### "Data varies across sources (±X AQI points)"
- **Meaning**: Different monitoring stations report different values
- **Cause**: 
  - Stations in different parts of city
  - Different sensor types
  - Micro-climate variations
- **Action**: We use the median value and highest confidence source

#### "Data is X hours old"
- **Meaning**: Last update was not recent
- **Cause**:
  - Station maintenance
  - Network issues
  - Sensor malfunction
- **Action**: Try refreshing or check nearby stations

#### "Limited pollutant data (only X pollutants)"
- **Meaning**: Not all pollutants are measured
- **Cause**:
  - Basic monitoring station
  - Sensor limitations
  - Data transmission issues
- **Action**: AQI is still valid, but detailed breakdown is limited

## 🛡️ Reliability Features

### 1. Median Filtering
When searching by city, we:
- Fetch multiple stations
- Calculate median AQI
- Select station closest to median
- **Why**: Avoids outliers (industrial zones, traffic hotspots)

### 2. Retry Logic
- Automatic retry on network failures
- Multiple API endpoints
- Timeout protection (10 seconds)

### 3. Fallback Mechanisms
```
Primary: CPCB/SAFAR official
   ↓ (if unavailable)
Fallback 1: WAQI by coordinates
   ↓ (if unavailable)
Fallback 2: WAQI by city search
   ↓ (if unavailable)
Error: "No reliable data available"
```

### 4. Data Logging
All fetches are logged with:
- Timestamp
- Query (city/coordinates)
- Success/failure
- Confidence score
- Source used

## 📈 Best Practices

### For Most Accurate Data

1. **Use GPS Location**
   - Most accurate station matching
   - Real-time location-based data
   - Highest confidence scores

2. **Check Major Cities First**
   - More monitoring stations
   - Government-verified sources
   - Better data coverage

3. **Verify Multi-Source Data**
   - Look for "Multi-Source Validation" badge
   - Check if sources agree (low std deviation)
   - Higher confidence when consensus exists

4. **Monitor Data Freshness**
   - Prefer data < 1 hour old
   - Refresh during peak pollution hours (morning/evening)
   - Check timestamp in validation panel

### Understanding AQI Variations

#### Normal Variations (Expected)
- **±10-20 AQI points**: Different parts of same city
- **±5-10 AQI points**: Different sensor types
- **Hourly changes**: Traffic patterns, weather changes

#### Concerning Variations (Investigate)
- **±50+ AQI points**: Possible sensor malfunction
- **Sudden spikes**: Check for local events (fires, construction)
- **Persistent 0 or 999**: Station offline

## 🔧 Technical Implementation

### Enhanced Fetcher (`reliable_aqi_fetcher.py`)
```python
from utils.reliable_aqi_fetcher import get_reliable_aqi

# Get validated AQI data
result = get_reliable_aqi(city="Delhi")

# Result includes:
# - aqi: Validated AQI value
# - confidence: Quality score (0-100%)
# - source: Data source name
# - validation: Multi-source comparison
# - iaqi: Pollutant breakdown
# - timestamp: Data freshness
```

### Data Monitor (`aqi_data_monitor.py`)
```python
from utils.aqi_data_monitor import check_data_quality

# Check for issues
warnings = check_data_quality(result)

# Returns list of warnings:
# - Low confidence alerts
# - Stale data warnings
# - Missing pollutant notices
# - Source disagreement flags
```

## 📊 Data Quality Metrics

### Session Statistics
Track your data quality over time:
- **Total Requests**: Number of AQI fetches
- **Success Rate**: % of successful fetches
- **Average Confidence**: Mean quality score
- **Sources Used**: Diversity of data sources

### Interpreting Statistics
- **Success Rate > 95%**: Excellent API reliability
- **Avg Confidence > 80%**: High-quality data sources
- **Multiple Sources**: Better validation coverage

## 🚨 Troubleshooting

### "No reliable stations found"
**Causes**:
- Remote location with no nearby stations
- All nearby stations offline
- Network connectivity issues

**Solutions**:
1. Try nearby major city
2. Check internet connection
3. Wait 5 minutes and retry (station may be updating)

### "Low confidence score"
**Causes**:
- Limited sensor coverage
- Old data
- Single pollutant measurement

**Solutions**:
1. Check timestamp - may need refresh
2. Try different location with more stations
3. Data is still usable but less detailed

### "Data varies across sources"
**Causes**:
- Multiple stations in different areas
- Different measurement methods
- Micro-climate variations

**Solutions**:
1. We automatically select best source
2. Check validation panel for details
3. Consider median value as most representative

## 📚 Additional Resources

### Official Data Sources
- **CPCB**: https://cpcb.nic.in/
- **SAFAR**: https://safar.tropmet.res.in/
- **WAQI**: https://waqi.info/

### AQI Standards
- **India AQI**: Based on CPCB standards
- **US EPA AQI**: International comparison
- **WHO Guidelines**: Health recommendations

### API Documentation
- **WAQI API**: https://aqicn.org/api/
- **Rate Limits**: 1000 requests/day (free tier)
- **Data Update Frequency**: Every 1 hour

## 🎓 Understanding AQI Calculation

### How AQI is Calculated
1. Measure individual pollutants (PM2.5, PM10, NO₂, etc.)
2. Convert each to sub-index using breakpoint tables
3. Take maximum sub-index as overall AQI
4. Dominant pollutant determines AQI category

### Why Different Sources May Vary
- **Sensor Location**: Roadside vs residential
- **Measurement Method**: Optical vs gravimetric
- **Averaging Period**: 1-hour vs 24-hour average
- **Calibration**: Sensor accuracy and maintenance

### Trust the Validation
Our multi-source validation:
- Identifies outliers
- Selects most representative value
- Flags suspicious readings
- Provides confidence metrics

## ✨ Summary

**Key Takeaways**:
1. ✅ We use multiple validated sources (WAQI + CPCB/SAFAR)
2. ✅ All data is validated for accuracy and freshness
3. ✅ Confidence scores help you assess data quality
4. ✅ Multi-source validation catches errors
5. ✅ Warnings alert you to potential issues

**Your data is reliable when**:
- Confidence score > 80%
- Multiple sources agree
- Timestamp < 1 hour old
- Government source available

**For maximum accuracy**:
- Use GPS location
- Check major cities
- Monitor validation panel
- Refresh during peak hours
