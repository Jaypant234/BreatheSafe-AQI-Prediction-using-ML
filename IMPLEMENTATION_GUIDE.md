# Implementation Guide: Reliable AQI Data System

## 🚀 Quick Start

### Step 1: Test the New System

Run the test script to verify everything works:

```bash
cd aqi_project
python test_reliable_aqi.py
```

This will:
- Test major cities (Delhi, Mumbai, etc.)
- Test coordinate-based lookup
- Show data quality metrics
- Verify multi-source validation

### Step 2: Update Your App

You have two options:

#### Option A: Use Enhanced Home Page (Recommended)

Replace your current home page with the enhanced version:

```bash
# Backup original
cp pages/home.py pages/home_original.py

# Use enhanced version
cp pages/home_enhanced.py pages/home.py
```

#### Option B: Integrate into Existing Pages

Add to your existing pages:

```python
# At the top of your page file
from utils.reliable_aqi_fetcher import get_reliable_aqi
from utils.aqi_data_monitor import check_data_quality, log_aqi_fetch

# Replace your existing fetch functions
@st.cache_data(ttl=300)
def fetch_city_aqi(city):
    result = get_reliable_aqi(city=city)
    if result:
        log_aqi_fetch(city, result, True)
        return result
    log_aqi_fetch(city, {}, False)
    return None

# Check data quality
if result:
    warnings = check_data_quality(result)
    if warnings:
        for warning in warnings:
            st.warning(warning)
```

### Step 3: Update Compare Page

Update `pages/compare.py`:

```python
# Replace the fetch_city_aqi function
from utils.reliable_aqi_fetcher import get_reliable_aqi

@st.cache_data(ttl=300, show_spinner=False)
def fetch_city_aqi(city: str):
    """Fetch with validation"""
    result = get_reliable_aqi(city=city)
    if result:
        return {
            "city": city,
            "aqi": result["aqi"],
            "station": result["station"],
            "lat": result.get("lat"),
            "lon": result.get("lon"),
            "confidence": result.get("confidence", 0),
            "source": result.get("source", "WAQI"),
        }
    return {"city": city, "aqi": None, "station": city, 
            "lat": None, "lon": None}
```

## 📊 Features You Get

### 1. Multi-Source Validation
- Automatically checks CPCB/SAFAR + WAQI
- Cross-validates when multiple sources available
- Selects highest confidence data

### 2. Data Quality Scoring
- 0-100% confidence score for each reading
- Based on freshness, completeness, and source reliability
- Visual indicators (✅ High, ⚠️ Medium, ❌ Low)

### 3. Automatic Filtering
- Removes invalid readings (0, 999, out of range)
- Filters outlier stations
- Uses median values for city searches

### 4. Quality Warnings
- Alerts for stale data (> 2 hours old)
- Warns about source disagreements
- Flags incomplete pollutant data

### 5. Session Monitoring
- Tracks all API requests
- Calculates success rates
- Monitors average confidence scores

## 🎯 Key Improvements Over Original

| Feature | Original | Enhanced |
|---------|----------|----------|
| Data Sources | WAQI only | WAQI + CPCB/SAFAR |
| Validation | Basic range check | Multi-source cross-validation |
| Quality Score | None | 0-100% confidence |
| Outlier Filtering | Median only | Median + validation |
| Freshness Check | None | Timestamp validation |
| Error Handling | Basic | Retry logic + fallbacks |
| Monitoring | None | Full session logging |
| Warnings | None | Real-time quality alerts |

## 🔧 Configuration

### Adjust Cache TTL

For more frequent updates:

```python
@st.cache_data(ttl=180)  # 3 minutes instead of 5
def fetch_city_aqi(city):
    return get_reliable_aqi(city=city)
```

### Adjust Confidence Thresholds

In your display code:

```python
confidence = result.get("confidence", 0)

if confidence >= 90:
    st.success(f"✅ Excellent data quality ({confidence}%)")
elif confidence >= 70:
    st.info(f"✓ Good data quality ({confidence}%)")
else:
    st.warning(f"⚠️ Limited data quality ({confidence}%)")
```

### Customize Validation

Modify `utils/reliable_aqi_fetcher.py`:

```python
# Change freshness requirement
def is_data_fresh(timestamp, max_age_hours=1):  # 1 hour instead of 2
    ...

# Adjust consensus threshold
has_consensus = std_dev < 20  # Stricter (was 30)
```

## 📈 Monitoring Your Data Quality

### View Session Statistics

Add to any page:

```python
from utils.aqi_data_monitor import get_session_stats

stats = get_session_stats()
if stats.get("total_requests", 0) > 0:
    st.sidebar.markdown("### 📊 Data Quality")
    st.sidebar.metric("Success Rate", stats["success_rate"])
    st.sidebar.metric("Avg Confidence", stats["avg_confidence"])
```

### Check Individual Reading Quality

```python
from utils.aqi_data_monitor import check_data_quality

result = get_reliable_aqi(city="Delhi")
warnings = check_data_quality(result)

if warnings:
    with st.expander("⚠️ Data Quality Warnings"):
        for warning in warnings:
            st.write(warning)
```

## 🐛 Troubleshooting

### Issue: "No reliable data available"

**Causes**:
- Remote location with no stations
- API rate limit reached
- Network connectivity issues

**Solutions**:
```python
# Add fallback message
result = get_reliable_aqi(city=city)
if not result:
    st.error(f"Unable to fetch data for {city}. Try:")
    st.write("- A nearby major city")
    st.write("- Refreshing in a few minutes")
    st.write("- Checking your internet connection")
```

### Issue: Low confidence scores

**Causes**:
- Limited sensor coverage
- Old data
- Single pollutant measurement

**Solutions**:
```python
# Show confidence and suggest alternatives
if result and result.get("confidence", 0) < 60:
    st.warning(f"Data quality is limited ({result['confidence']}%)")
    st.info("Try a nearby major city for better data coverage")
```

### Issue: Source disagreement warnings

**Causes**:
- Stations in different areas
- Different measurement methods

**Solutions**:
```python
# Show validation details
validation = result.get("validation", {})
if validation and not validation.get("has_consensus"):
    with st.expander("🔍 Why sources disagree"):
        st.write("Multiple stations report different values:")
        for src in validation.get("all_sources", []):
            st.write(f"- {src['source']}: AQI {src['aqi']}")
        st.write("\nWe use the highest confidence source.")
```

## 🎨 UI Enhancements

### Add Confidence Badge

```python
confidence = result.get("confidence", 0)
badge_color = "#22c55e" if confidence >= 80 else "#eab308" if confidence >= 60 else "#ef4444"
badge_icon = "✅" if confidence >= 80 else "⚠️" if confidence >= 60 else "❌"

st.markdown(
    f'<div style="display:inline-block;background:{badge_color}22;'
    f'border:1px solid {badge_color};border-radius:8px;'
    f'padding:0.3rem 0.8rem;font-size:0.8rem;">'
    f'{badge_icon} {confidence:.0f}% Confidence</div>',
    unsafe_allow_html=True
)
```

### Show Data Source

```python
source = result.get("source", "Unknown")
source_icon = "🏛️" if "CPCB" in source or "SAFAR" in source else "🌐"

st.caption(f"{source_icon} Data from: {source}")
```

### Display Validation Info

```python
validation = result.get("validation", {})
if validation and validation.get("sources_checked", 0) > 1:
    st.info(
        f"✓ Validated across {validation['sources_checked']} sources • "
        f"Median: {validation['median_aqi']} • "
        f"Variance: ±{validation['std_deviation']:.0f}"
    )
```

## 📚 API Reference

### `get_reliable_aqi(city=None, lat=None, lon=None)`

Fetch validated AQI data.

**Parameters**:
- `city` (str): City name (e.g., "Delhi")
- `lat` (float): Latitude for geo-lookup
- `lon` (float): Longitude for geo-lookup

**Returns**:
```python
{
    "aqi": 150,                    # Validated AQI value
    "station": "Delhi - ITO",      # Station name
    "lat": 28.6139,                # Latitude
    "lon": 77.2090,                # Longitude
    "source": "CPCB/SAFAR",        # Data source
    "confidence": 95.0,            # Quality score (0-100)
    "timestamp": "2024-01-15T10:30:00+05:30",
    "iaqi": {                      # Pollutant breakdown
        "pm25": {"v": 85.5, "unit": "μg/m³"},
        "pm10": {"v": 120.0, "unit": "μg/m³"},
        ...
    },
    "validation": {                # Multi-source validation
        "sources_checked": 3,
        "median_aqi": 148,
        "mean_aqi": 150,
        "std_deviation": 5.2,
        "has_consensus": True,
        "all_sources": [...]
    }
}
```

### `check_data_quality(result)`

Check data quality and return warnings.

**Parameters**:
- `result` (dict): Result from `get_reliable_aqi()`

**Returns**:
```python
[
    "⚠️ Low confidence score (45%) - data may be incomplete",
    "⚠️ Data is 3.2 hours old",
    "⚠️ Limited pollutant data (only 2 pollutants available)"
]
```

### `log_aqi_fetch(query, result, success)`

Log AQI fetch for monitoring.

**Parameters**:
- `query` (str): Search query (city name or "geo:lat,lon")
- `result` (dict): Fetch result
- `success` (bool): Whether fetch succeeded

### `get_session_stats()`

Get session statistics.

**Returns**:
```python
{
    "total_requests": 15,
    "successful": 14,
    "failed": 1,
    "success_rate": "93.3%",
    "avg_confidence": "87.5%",
    "sources_used": {
        "CPCB/SAFAR": 5,
        "WAQI Geo": 7,
        "WAQI Search": 2
    }
}
```

## ✅ Testing Checklist

Before deploying:

- [ ] Run `test_reliable_aqi.py` successfully
- [ ] Test major cities (Delhi, Mumbai, Bengaluru)
- [ ] Test GPS location lookup
- [ ] Test city search
- [ ] Verify confidence scores display
- [ ] Check warning messages appear
- [ ] Confirm multi-source validation works
- [ ] Test with poor network (should handle gracefully)
- [ ] Verify session statistics tracking
- [ ] Check data freshness warnings

## 🚀 Deployment

### Local Development
```bash
streamlit run app.py
```

### Production (Render/Heroku)
No changes needed - the new system uses the same WAQI API token.

### Environment Variables
```bash
# .env file (already configured)
OPENWEATHER_API_KEY=your_key_here
```

## 📞 Support

If you encounter issues:

1. Check `DATA_ACCURACY_GUIDE.md` for detailed explanations
2. Run `test_reliable_aqi.py` to diagnose problems
3. Check logs in `logs/` directory
4. Verify API token is valid

## 🎉 You're Done!

Your AQI app now has:
- ✅ Multi-source validation
- ✅ Quality scoring
- ✅ Automatic error handling
- ✅ Real-time monitoring
- ✅ User-friendly warnings

The data you provide is now **more accurate and reliable** than ever!
