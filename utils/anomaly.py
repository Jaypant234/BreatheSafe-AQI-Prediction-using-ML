"""
Anomaly Detection & Smart Alerts
- Z-score based spike detection
- Rolling baseline comparison
- Threshold alert system
- SAFAR API integration
"""
import numpy as np
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional

WAQI_TOKEN = "4d3d65b45c3cb9ce071a9164d95ee10f8397d76c"

# ── SAFAR cities (Indian govt system) ────────────────────────────────────────
SAFAR_CITIES = {
    "Delhi":   "delhi",
    "Mumbai":  "mumbai",
    "Pune":    "pune",
    "Ahmedabad": "ahmedabad",
    "Chennai": "chennai",
}

def fetch_safar(city: str) -> Optional[Dict]:
    """
    Fetch AQI from SAFAR (System of Air Quality and Weather Forecasting).
    SAFAR provides official Indian govt AQI + 3-day forecast.
    """
    city_slug = SAFAR_CITIES.get(city)
    if not city_slug:
        return None
    try:
        # SAFAR public API endpoint
        url = f"https://safar.iitm.ac.in/api/v1/aqi/{city_slug}"
        r = requests.get(url, timeout=8, headers={"User-Agent": "BreatheSafe/1.0"})
        if r.status_code == 200:
            d = r.json()
            return {
                "aqi":      d.get("aqi"),
                "pm25":     d.get("pm25"),
                "pm10":     d.get("pm10"),
                "forecast": d.get("forecast", []),
                "source":   "SAFAR (IITM)",
            }
    except Exception:
        pass
    # Fallback: use WAQI search for SAFAR-monitored cities
    try:
        url = f"https://api.waqi.info/feed/{city_slug}/?token={WAQI_TOKEN}"
        r = requests.get(url, timeout=8).json()
        if r["status"] == "ok":
            return {
                "aqi":      r["data"]["aqi"],
                "pm25":     r["data"].get("iaqi", {}).get("pm25", {}).get("v"),
                "pm10":     r["data"].get("iaqi", {}).get("pm10", {}).get("v"),
                "forecast": [],
                "source":   "WAQI (SAFAR fallback)",
            }
    except Exception:
        pass
    return None


# ── Anomaly Detection ─────────────────────────────────────────────────────────
def detect_anomalies(aqi_series: List[float], window: int = 6,
                     z_threshold: float = 2.0) -> List[Dict]:
    """
    Detect anomalies in an AQI time series using Z-score method.
    Returns list of anomaly dicts with index, value, severity.
    """
    if len(aqi_series) < window + 1:
        return []

    anomalies = []
    arr = np.array(aqi_series, dtype=float)

    for i in range(window, len(arr)):
        window_data = arr[i - window:i]
        mean = np.mean(window_data)
        std  = np.std(window_data)
        if std == 0:
            continue
        z = abs(arr[i] - mean) / std
        if z > z_threshold:
            pct_change = ((arr[i] - mean) / mean) * 100
            severity = "critical" if z > 3.5 else "high" if z > 2.5 else "moderate"
            anomalies.append({
                "index":      i,
                "value":      arr[i],
                "baseline":   round(mean, 1),
                "z_score":    round(z, 2),
                "pct_change": round(pct_change, 1),
                "severity":   severity,
                "direction":  "spike" if arr[i] > mean else "drop",
            })
    return anomalies


def generate_aqi_history(base_aqi: float, hours: int = 48) -> List[float]:
    """Generate realistic AQI history for anomaly demo."""
    np.random.seed(42)
    factors = [0.82,0.80,0.78,0.76,0.78,0.85,0.95,1.18,1.22,1.15,1.05,1.00,
               0.98,0.97,1.00,1.05,1.10,1.14,1.18,1.15,1.10,1.05,0.95,0.88]
    history = []
    for i in range(hours):
        h = i % 24
        val = base_aqi * factors[h] * np.random.uniform(0.95, 1.05)
        # Inject 2 artificial spikes
        if i == 14: val *= 2.2
        if i == 35: val *= 1.9
        history.append(round(max(10, min(500, val)), 1))
    return history


# ── Alert System ──────────────────────────────────────────────────────────────
AQI_THRESHOLDS = {
    "Good":         50,
    "Satisfactory": 100,
    "Moderate":     200,
    "Poor":         300,
    "Very Poor":    400,
}

def check_threshold_alerts(current_aqi: float, user_threshold: int,
                            place: str) -> List[Dict]:
    """Check if current AQI crosses user-defined threshold."""
    alerts = []
    if current_aqi > user_threshold:
        severity = "critical" if current_aqi > 300 else "high" if current_aqi > 200 else "moderate"
        alerts.append({
            "type":     "threshold",
            "title":    f"⚠️ AQI Alert — {place}",
            "message":  f"AQI {current_aqi:.0f} has crossed your threshold of {user_threshold}",
            "severity": severity,
            "time":     datetime.now().strftime("%H:%M"),
            "aqi":      current_aqi,
        })
    return alerts


def predict_bad_air_day(weekly_forecast: List[float], threshold: int = 200) -> List[Dict]:
    """Predict which upcoming days will exceed threshold."""
    warnings = []
    from datetime import datetime, timedelta
    for i, aqi in enumerate(weekly_forecast):
        if aqi > threshold:
            d = datetime.now() + timedelta(days=i)
            warnings.append({
                "day":      d.strftime("%A"),
                "date":     d.strftime("%d %b"),
                "aqi":      aqi,
                "days_away": i,
            })
    return warnings


def morning_digest(aqi: float, place: str, forecast_today: List[float]) -> Dict:
    """Generate a morning AQI digest summary."""
    if not forecast_today:
        return {}
    peak_aqi  = max(forecast_today)
    best_aqi  = min(forecast_today)
    peak_hour = forecast_today.index(peak_aqi)
    best_hour = forecast_today.index(best_aqi)

    def cat(v):
        if v <= 50:   return "Good"
        if v <= 100:  return "Satisfactory"
        if v <= 200:  return "Moderate"
        if v <= 300:  return "Poor"
        if v <= 400:  return "Very Poor"
        return "Severe"

    advice = ("Great day for outdoor activities!" if aqi <= 100
              else "Limit outdoor time today." if aqi <= 200
              else "Stay indoors as much as possible.")

    return {
        "place":      place,
        "current":    aqi,
        "category":   cat(aqi),
        "peak_aqi":   peak_aqi,
        "peak_hour":  f"{peak_hour:02d}:00",
        "best_aqi":   best_aqi,
        "best_hour":  f"{best_hour:02d}:00",
        "advice":     advice,
        "date":       datetime.now().strftime("%A, %d %B %Y"),
    }
