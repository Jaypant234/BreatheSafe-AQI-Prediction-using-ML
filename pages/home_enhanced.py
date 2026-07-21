"""
Enhanced Home / Dashboard with Reliable Multi-Source AQI Data
Uses validated data from WAQI + CPCB/SAFAR with quality monitoring
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.reliable_aqi_fetcher import get_reliable_aqi, AQIValidator
from utils.aqi_data_monitor import log_aqi_fetch, check_data_quality, get_session_stats
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

# Import your existing helper functions
from pages.home import (
    ALL_CITIES, WMO_ICONS, get_weather, get_location, aqi_meta,
    get_weather_animation, render_weather_particles
)

# ══════════════════════════════════════════════════════════════════════════════
# ENHANCED API HELPERS WITH VALIDATION
# ══════════════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=300, show_spinner=False)
def fetch_reliable_aqi_geo(lat, lon):
    """Fetch AQI by coordinates with validation"""
    result = get_reliable_aqi(lat=lat, lon=lon)
    
    if result:
        log_aqi_fetch(f"geo:{lat},{lon}", result, True)
        return result
    
    log_aqi_fetch(f"geo:{lat},{lon}", {}, False)
    return None

@st.cache_data(ttl=300, show_spinner=False)
def fetch_reliable_aqi_city(city):
    """Fetch AQI by city name with multi-source validation"""
    result = get_reliable_aqi(city=city)
    
    if result:
        log_aqi_fetch(city, result, True)
        return result
    
    log_aqi_fetch(city, {}, False)
    return None

def apply_result_enhanced(res, label=""):
    """Apply result to session state with enhanced metadata"""
    st.session_state.update({
        "calculated_aqi": res["aqi"],
        "aqi_station": res["station"],
        "display_place": label or res["station"],
        "search_results": [],
        "iaqi_data": res.get("iaqi", {}),
        "station_lat": res.get("lat"),
        "station_lon": res.get("lon"),
        "aqi_source": res.get("source", "WAQI"),
        "aqi_confidence": res.get("confidence", 0),
        "aqi_timestamp": res.get("timestamp"),
        "aqi_validation": res.get("validation", {}),
        "aqi_attribution": res.get("attribution", []),
    })
    if res.get("lat") and res.get("lon"):
        st.session_state["weather_coords"] = (res["lat"], res["lon"])

# ══════════════════════════════════════════════════════════════════════════════
# PAGE HEADER WITH DATA QUALITY INDICATOR
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
/* Data quality badge */
.quality-badge{
    display:inline-flex;align-items:center;gap:.4rem;
    padding:.35rem .8rem;border-radius:8px;font-size:.75rem;
    font-weight:600;border:1px solid;
}
.quality-high{background:rgba(34,197,94,.15);border-color:rgba(34,197,94,.4);color:#22c55e;}
.quality-medium{background:rgba(234,179,8,.15);border-color:rgba(234,179,8,.4);color:#eab308;}
.quality-low{background:rgba(239,68,68,.15);border-color:rgba(239,68,68,.4);color:#ef4444;}

/* Validation info panel */
.validation-panel{
    background:rgba(102,126,234,.08);
    border:1px solid rgba(102,126,234,.25);
    border-radius:12px;padding:.8rem 1rem;
    margin:.8rem 0;font-size:.82rem;
}
</style>
""", unsafe_allow_html=True)

now = datetime.now()
st.markdown(
    f'<div style="display:flex;justify-content:space-between;align-items:center;'
    f'margin-bottom:1.5rem;animation:fadeUp .5s ease;">'
    f'<div><h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">🌿 Enhanced Air Quality Dashboard</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'{now.strftime("%A, %d %B %Y  •  %I:%M %p")} • Multi-Source Validated Data</p></div>'
    f'<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);'
    f'border-radius:12px;padding:.5rem 1rem;color:rgba(255,255,255,.5);font-size:.82rem;">'
    f'📡 WAQI + CPCB/SAFAR + Validation</div></div>',
    unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# LOCATION CONTROLS (Same as original)
# ══════════════════════════════════════════════════════════════════════════════

st.markdown('<p class="section-title">📍 Find Your Location</p>', unsafe_allow_html=True)

try:
    from streamlit_js_eval import get_geolocation
    GPS_AVAILABLE = True
except ImportError:
    GPS_AVAILABLE = False

if "gps_requested" not in st.session_state:
    st.session_state["gps_requested"] = False

col_a, col_b, col_c = st.columns([1.1, 2.2, 0.7])

with col_a:
    gps_btn = st.button("📡 Use My GPS Location", use_container_width=True,
                        help="Uses your device's GPS for exact location")
with col_b:
    query = st.text_input("s", placeholder="🔍  Search any city, town, area in India…",
                          label_visibility="collapsed", key="search_box")
with col_c:
    search_btn = st.button("Search →", use_container_width=True)

# GPS flow
if gps_btn:
    st.session_state["gps_requested"] = True
    st.rerun()

if st.session_state["gps_requested"] and GPS_AVAILABLE:
    loc = get_geolocation()
    if loc and isinstance(loc, dict) and "coords" in loc:
        coords = loc["coords"]
        lat = coords.get("latitude")
        lon = coords.get("longitude")
        if lat and lon:
            st.session_state["gps_requested"] = False
            with st.spinner(f"🔍 Finding nearest AQI station (validating data quality)…"):
                res = fetch_reliable_aqi_geo(lat, lon)
            if res:
                apply_result_enhanced(res, label=res["station"])
                st.success(f"✅ GPS → **{res['station']}** → AQI **{res['aqi']}** (Confidence: {res['confidence']}%)")
                st.rerun()
            else:
                st.error("No reliable station found for your GPS location.")
                st.session_state["gps_requested"] = False
    elif st.session_state["gps_requested"]:
        st.info("📡 Requesting GPS… Please allow location access.")

elif gps_btn and not GPS_AVAILABLE:
    with st.spinner("📡 Detecting location via IP…"):
        ip_city, lat, lon = get_location()
    with st.spinner(f"🔍 Finding nearest station to {ip_city}…"):
        res = fetch_reliable_aqi_geo(lat, lon)
    if res:
        apply_result_enhanced(res, label=ip_city or res["station"])
        st.success(f"✅ {ip_city} → **{res['station']}** → AQI **{res['aqi']}**")
        st.rerun()
    else:
        st.error("Could not fetch reliable data. Try searching manually.")

# Search
if search_btn and query.strip():
    with st.spinner(f"Searching '{query}' and validating data quality…"):
        res = fetch_reliable_aqi_city(query.strip())
    if res:
        apply_result_enhanced(res, label=query.strip().title())
        st.success(f"✅ Found **{res['station']}** → AQI **{res['aqi']}** (Confidence: {res['confidence']}%)")
        st.rerun()
    else:
        st.warning(f"No reliable stations found for '{query}'.")

# State + city picker
st.markdown("<p style='color:rgba(255,255,255,.4);font-size:.8rem;margin:.8rem 0 .2rem;'>⚡ Browse all India cities by state</p>", unsafe_allow_html=True)
col_state, col_city = st.columns([1, 2])
with col_state:
    state = st.selectbox("State", list(ALL_CITIES.keys()), label_visibility="collapsed", key="state_sel")
with col_city:
    cities = ALL_CITIES[state]
    city_pick = st.selectbox("City", ["— select city —"] + cities, label_visibility="collapsed", key="city_sel")
    if city_pick != "— select city —" and city_pick != st.session_state.get("_last_city"):
        st.session_state["_last_city"] = city_pick
        with st.spinner(f"Fetching {city_pick} with validation…"):
            res = fetch_reliable_aqi_city(city_pick)
        if res:
            apply_result_enhanced(res, label=city_pick)
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# RESULTS WITH DATA QUALITY INDICATORS
# ══════════════════════════════════════════════════════════════════════════════

aqi = st.session_state.get("calculated_aqi")

if aqi is None:
    st.markdown("""
    <div style="text-align:center;padding:4rem 2rem;animation:fadeUp .6s ease;">
        <div style="font-size:5rem;animation:float 3s ease-in-out infinite;">🌿</div>
        <h2 style="color:white;margin:1rem 0 .5rem;">Search any city for validated AQI data</h2>
        <p style="color:rgba(255,255,255,.4);">Multi-source validation • 700+ CPCB, SAFAR & WAQI stations</p>
    </div>""", unsafe_allow_html=True)
    
    # Show session stats if available
    stats = get_session_stats()
    if stats.get("total_requests", 0) > 0:
        st.markdown(f"""
        <div class="validation-panel">
            <strong>📊 Session Statistics:</strong><br>
            Requests: {stats['total_requests']} | Success Rate: {stats['success_rate']} | 
            Avg Confidence: {stats['avg_confidence']}
        </div>
        """, unsafe_allow_html=True)
    
    st.stop()

# Get all metadata
cat, color, emoji, msg = aqi_meta(aqi)
station = st.session_state.get("aqi_station", "")
place = st.session_state.get("display_place", station)
iaqi = st.session_state.get("iaqi_data", {})
source = st.session_state.get("aqi_source", "WAQI")
confidence = st.session_state.get("aqi_confidence", 0)
timestamp = st.session_state.get("aqi_timestamp")
validation = st.session_state.get("aqi_validation", {})
coords = st.session_state.get("weather_coords")

# Data quality badge
quality_class = "quality-high" if confidence >= 80 else "quality-medium" if confidence >= 60 else "quality-low"
quality_icon = "✅" if confidence >= 80 else "⚠️" if confidence >= 60 else "❌"

st.markdown(
    f'<div style="display:flex;gap:.6rem;align-items:center;margin-bottom:.8rem;">'
    f'<div class="src-badge">📍 {station} &nbsp;|&nbsp; 📡 {source}</div>'
    f'<div class="quality-badge {quality_class}">{quality_icon} {confidence:.0f}% Confidence</div>'
    f'</div>',
    unsafe_allow_html=True)

# Check data quality and show warnings
warnings = check_data_quality({
    "aqi": aqi,
    "confidence": confidence,
    "timestamp": timestamp,
    "iaqi": iaqi,
    "validation": validation,
})

if warnings:
    warning_html = "<br>".join(warnings)
    st.markdown(
        f'<div class="validation-panel" style="border-color:rgba(234,179,8,.4);">'
        f'{warning_html}</div>',
        unsafe_allow_html=True)

# Multi-source validation info
if validation and validation.get("sources_checked", 0) > 1:
    sources_checked = validation["sources_checked"]
    has_consensus = validation.get("has_consensus", False)
    consensus_icon = "✅" if has_consensus else "⚠️"
    
    st.markdown(
        f'<div class="validation-panel">'
        f'<strong>{consensus_icon} Multi-Source Validation:</strong><br>'
        f'Checked {sources_checked} sources • '
        f'Median AQI: {validation.get("median_aqi")} • '
        f'Std Dev: ±{validation.get("std_deviation", 0):.1f} • '
        f'{"Strong consensus" if has_consensus else "Moderate variance"}'
        f'</div>',
        unsafe_allow_html=True)
    
    # Show all sources in expander
    with st.expander("🔍 View All Data Sources"):
        for src_info in validation.get("all_sources", []):
            st.markdown(
                f"**{src_info['source']}**: AQI {src_info['aqi']} "
                f"(Confidence: {src_info['confidence']:.0f}%)")

# Weather animation
weather = None
wcode = 0
if coords:
    weather = get_weather(coords[0], coords[1])
    if weather:
        wcode = weather.get("code", 0)

anim_type = get_weather_animation(aqi, wcode)
render_weather_particles(anim_type, wcode)

# ══════════════════════════════════════════════════════════════════════════════
# MAIN DISPLAY (Same as original but with enhanced pollutant data)
# ══════════════════════════════════════════════════════════════════════════════

c1, c2, c3 = st.columns([1.2, 1, 1])

with c1:
    wx_icon = WMO_ICONS.get(wcode, "🌡️") if weather else ""
    st.markdown(
        f'<div class="aqi-hero weather-{anim_type}" '
        f'style="background:linear-gradient(135deg,{color}33,{color}11);'
        f'border:1px solid {color}55;border-radius:24px;padding:2rem;text-align:center;">'
        f'<div style="font-size:3.5rem;animation:pulse 2s infinite;">{emoji}</div>'
        f'<div style="font-size:4.5rem;font-weight:900;color:{color};line-height:1;margin:.3rem 0;">{aqi}</div>'
        f'<div style="font-size:1rem;font-weight:700;color:{color};letter-spacing:3px;">{cat.upper()}</div>'
        f'<div style="color:rgba(255,255,255,.5);font-size:.85rem;margin-top:.8rem;">{msg}</div>'
        f'<div style="margin-top:.8rem;font-size:.8rem;color:rgba(255,255,255,.35);">'
        f'📍 {place} &nbsp; {wx_icon}</div>'
        f'</div>', unsafe_allow_html=True)

with c2:
    fig_g = go.Figure(go.Indicator(
        mode="gauge+number", value=aqi,
        number={"font": {"color": "white", "size": 34}},
        gauge={
            "axis": {"range": [0, 500], "tickcolor": "rgba(255,255,255,.3)",
                    "tickfont": {"color": "rgba(255,255,255,.4)", "size": 9}},
            "bar": {"color": color, "thickness": .25},
            "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
            "steps": [
                {"range": [0, 50], "color": "rgba(34,197,94,.2)"},
                {"range": [50, 100], "color": "rgba(132,204,22,.2)"},
                {"range": [100, 200], "color": "rgba(234,179,8,.2)"},
                {"range": [200, 300], "color": "rgba(249,115,22,.2)"},
                {"range": [300, 400], "color": "rgba(239,68,68,.2)"},
                {"range": [400, 500], "color": "rgba(127,29,29,.2)"},
            ],
        }))
    fig_g.update_layout(height=220, margin=dict(l=20, r=20, t=20, b=10),
                        paper_bgcolor="rgba(0,0,0,0)", font_color="white")
    st.plotly_chart(fig_g, use_container_width=True)

with c3:
    tc = "#22c55e" if aqi <= 100 else "#eab308" if aqi <= 200 else "#ef4444"
    tips = [
        ("🏃 Exercise", "Safe outdoors" if aqi <= 100 else "Indoors only" if aqi <= 200 else "Avoid all"),
        ("👶 Children", "Play outside" if aqi <= 100 else "Limit time" if aqi <= 200 else "Stay inside"),
        ("🪟 Windows", "Open freely" if aqi <= 100 else "Early morning" if aqi <= 200 else "Keep closed"),
        ("😷 Mask", "Not needed" if aqi <= 100 else "Recommended" if aqi <= 200 else "N95 required"),
        ("🐕 Pets", "Normal walk" if aqi <= 100 else "Short walk" if aqi <= 200 else "Minimal only"),
        ("🌿 Plants", "Enjoy outdoors" if aqi <= 100 else "Water indoors" if aqi <= 200 else "Keep inside"),
    ]
    tips_html = "".join(
        f'<div class="tip-row" style="border-left-color:{tc};">'
        f'<span style="color:rgba(255,255,255,.75);font-size:.82rem;">{t}</span>'
        f'<span style="color:{tc};font-size:.78rem;font-weight:600;">{v}</span></div>'
        for t, v in tips)
    st.markdown(tips_html, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# POLLUTANT BREAKDOWN (Enhanced with real data indicators)
# ══════════════════════════════════════════════════════════════════════════════

st.markdown('<p class="section-title">🧪 Pollutant Levels (Validated Data)</p>', unsafe_allow_html=True)

pollutants = []
for name, key, limit, color_code in [
    ("PM2.5", "pm25", 250, "#ef4444"),
    ("PM10", "pm10", 350, "#f97316"),
    ("NO₂", "no2", 200, "#eab308"),
    ("SO₂", "so2", 200, "#a78bfa"),
    ("CO", "co", 10, "#667eea"),
    ("O₃", "o3", 200, "#22c55e"),
]:
    if key in iaqi:
        value = iaqi[key].get("v", 0)
        unit = iaqi[key].get("unit", "μg/m³")
        is_real = True
    else:
        # Estimate if not available
        value = round((aqi / 150) * (limit * 0.6), 1)
        unit = "μg/m³"
        is_real = False
    
    pollutants.append((name, value, limit, color_code, is_real, unit))

ph = '<div class="poll-grid">'
for name, val, lim, clr, is_real, unit in pollutants:
    pct = min(100, val / lim * 100)
    status = "Safe" if pct < 50 else "Caution" if pct < 80 else "Danger"
    data_badge = "📡 Live" if is_real else "📊 Est."
    
    ph += (f'<div class="poll-card">'
           f'<div style="display:flex;justify-content:space-between;margin-bottom:.5rem;">'
           f'<span style="color:white;font-weight:600;font-size:.9rem;">{name} <span style="font-size:.7rem;color:rgba(255,255,255,.4);">{data_badge}</span></span>'
           f'<span style="color:{clr};font-weight:700;font-size:.9rem;">{val}</span></div>'
           f'<div style="background:rgba(255,255,255,.08);border-radius:4px;height:8px;">'
           f'<div style="width:{pct:.0f}%;background:{clr};height:8px;border-radius:4px;'
           f'transition:width 1s ease;"></div></div>'
           f'<div style="display:flex;justify-content:space-between;margin-top:.3rem;">'
           f'<span style="color:rgba(255,255,255,.3);font-size:.7rem;">Limit: {lim} {unit}</span>'
           f'<span style="color:{clr};font-size:.7rem;font-weight:600;">{status}</span>'
           f'</div></div>')
ph += "</div>"
st.markdown(ph, unsafe_allow_html=True)

# Show data quality summary
real_count = sum(1 for _, _, _, _, is_real, _ in pollutants if is_real)
st.markdown(
    f'<p style="color:rgba(255,255,255,.4);font-size:.78rem;margin-top:.5rem;">'
    f'📡 {real_count}/6 pollutants from live sensors • '
    f'{6 - real_count} estimated from AQI</p>',
    unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# Session statistics
stats = get_session_stats()
if stats.get("total_requests", 0) > 0:
    st.markdown('<p class="section-title">📊 Data Quality Statistics (This Session)</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Requests", stats["total_requests"])
    with col2:
        st.metric("Success Rate", stats["success_rate"])
    with col3:
        st.metric("Avg Confidence", stats["avg_confidence"])
    with col4:
        sources_count = len(stats.get("sources_used", {}))
        st.metric("Sources Used", sources_count)
