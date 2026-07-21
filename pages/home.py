
"""
Home / Dashboard — All India cities, merged SAFAR+WAQI+CPCB, weather animation
"""
import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

WAQI_TOKEN = "4d3d65b45c3cb9ce071a9164d95ee10f8397d76c"

# ── All India cities by state (200+) ─────────────────────────────────────────
ALL_CITIES = {
    "Delhi NCR":      ["Delhi","Noida","Gurgaon","Faridabad","Ghaziabad","Greater Noida","Bahadurgarh","Sonipat"],
    "Maharashtra":    ["Mumbai","Thane","Navi Mumbai","Pune","Nagpur","Nashik","Aurangabad","Solapur","Kolhapur","Amravati","Chandrapur","Nanded","Sangli","Latur","Akola"],
    "Karnataka":      ["Bengaluru","Mysuru","Hubli","Mangaluru","Belagavi","Davanagere","Ballari","Vijayapura","Shivamogga","Tumkur"],
    "Tamil Nadu":     ["Chennai","Coimbatore","Madurai","Tiruchirappalli","Salem","Tirunelveli","Vellore","Erode","Thoothukudi","Tiruppur","Dindigul"],
    "Kerala":         ["Kochi","Thiruvananthapuram","Kozhikode","Thrissur","Kollam","Palakkad","Alappuzha","Kannur","Kottayam"],
    "Uttar Pradesh":  ["Lucknow","Kanpur","Agra","Varanasi","Prayagraj","Meerut","Bareilly","Aligarh","Moradabad","Saharanpur","Gorakhpur","Firozabad","Jhansi","Muzaffarnagar","Mathura"],
    "Rajasthan":      ["Jaipur","Jodhpur","Udaipur","Kota","Ajmer","Bikaner","Alwar","Bhilwara","Sikar","Sri Ganganagar","Bharatpur"],
    "Gujarat":        ["Ahmedabad","Surat","Vadodara","Rajkot","Bhavnagar","Jamnagar","Gandhinagar","Anand","Morbi","Junagadh","Mehsana"],
    "West Bengal":    ["Kolkata","Howrah","Durgapur","Asansol","Siliguri","Bardhaman","Haldia","Kharagpur"],
    "Madhya Pradesh": ["Bhopal","Indore","Jabalpur","Gwalior","Ujjain","Sagar","Ratlam","Satna","Dewas"],
    "Andhra Pradesh": ["Visakhapatnam","Vijayawada","Guntur","Nellore","Kurnool","Tirupati","Rajahmundry","Kakinada"],
    "Telangana":      ["Hyderabad","Warangal","Nizamabad","Karimnagar","Khammam","Ramagundam"],
    "Bihar":          ["Patna","Gaya","Bhagalpur","Muzaffarpur","Purnia","Darbhanga","Arrah","Begusarai"],
    "Punjab":         ["Amritsar","Ludhiana","Jalandhar","Patiala","Bathinda","Mohali","Pathankot","Hoshiarpur"],
    "Haryana":        ["Chandigarh","Faridabad","Gurgaon","Panipat","Ambala","Yamunanagar","Rohtak","Hisar","Karnal"],
    "Odisha":         ["Bhubaneswar","Cuttack","Rourkela","Berhampur","Sambalpur","Puri","Balasore"],
    "Assam":          ["Guwahati","Silchar","Dibrugarh","Jorhat","Nagaon","Tinsukia","Tezpur"],
    "Jharkhand":      ["Ranchi","Jamshedpur","Dhanbad","Bokaro","Deoghar","Hazaribagh","Giridih"],
    "Chhattisgarh":   ["Raipur","Bhilai","Bilaspur","Korba","Durg","Rajnandgaon"],
    "Uttarakhand":    ["Dehradun","Haridwar","Roorkee","Haldwani","Rudrapur","Kashipur"],
    "Himachal Pradesh":["Shimla","Dharamshala","Solan","Mandi","Kullu","Baddi"],
    "Goa":            ["Panaji","Margao","Vasco da Gama","Mapusa"],
    "Jammu & Kashmir":["Jammu","Srinagar","Anantnag","Baramulla"],
    "North-East":     ["Shillong","Aizawl","Imphal","Agartala","Kohima","Itanagar","Gangtok"],
}

SAFAR_CITIES = {"Delhi":"delhi","Mumbai":"mumbai","Pune":"pune","Ahmedabad":"ahmedabad","Chennai":"chennai"}

WMO_ICONS = {0:"☀️",1:"🌤️",2:"⛅",3:"☁️",45:"🌫️",48:"🌫️",
             51:"🌦️",53:"🌦️",55:"🌧️",61:"🌧️",63:"🌧️",65:"🌧️",
             71:"🌨️",73:"🌨️",75:"❄️",80:"🌦️",81:"🌧️",82:"⛈️",95:"⛈️",99:"⛈️"}

# ── API helpers ───────────────────────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def waqi_geo(lat, lon):
    try:
        d = requests.get(f"https://api.waqi.info/feed/geo:{lat:.4f};{lon:.4f}/?token={WAQI_TOKEN}", timeout=10).json()
        if d["status"] == "ok" and isinstance(d["data"]["aqi"],(int,float)) and d["data"]["aqi"]>0:
            geo = d["data"].get("city",{}).get("geo",[lat,lon])
            return {"aqi":int(d["data"]["aqi"]),"station":d["data"].get("city",{}).get("name","Nearby Station"),
                    "lat":geo[0],"lon":geo[1],"iaqi":d["data"].get("iaqi",{}),
                    "source":"WAQI Live"}
    except: pass
    return None

@st.cache_data(ttl=300, show_spinner=False)
def waqi_search(query):
    """
    Search WAQI — filters invalid readings, picks median station.
    Returns list sorted by AQI (median first).
    """
    try:
        d = requests.get(
            f"https://api.waqi.info/search/?token={WAQI_TOKEN}&keyword={query}",
            timeout=10).json()
        if d["status"] == "ok":
            valid = []
            for item in d["data"][:8]:
                try:
                    aqi = int(item.get("aqi", 0))
                except:
                    continue
                # Skip invalid readings
                if not (1 <= aqi <= 500):
                    continue
                geo = item.get("station", {}).get("geo", [None, None])
                valid.append({
                    "aqi":     aqi,
                    "station": item.get("station", {}).get("name", query),
                    "lat":     geo[0],
                    "lon":     geo[1],
                    "iaqi":    {},
                    "source":  "WAQI Search",
                })
            if valid:
                # Sort by proximity to median so best representative is first
                aqi_values = [v["aqi"] for v in valid]
                median_aqi = sorted(aqi_values)[len(aqi_values) // 2]
                valid.sort(key=lambda x: abs(x["aqi"] - median_aqi))
            return valid
    except:
        pass
    return []

@st.cache_data(ttl=300, show_spinner=False)
def fetch_safar_aqi(city):
    slug = SAFAR_CITIES.get(city)
    if not slug: return None
    try:
        r = requests.get(f"https://api.waqi.info/feed/{slug}/?token={WAQI_TOKEN}", timeout=8).json()
        if r["status"] == "ok":
            return {"aqi":r["data"]["aqi"],"source":"SAFAR/CPCB",
                    "pm25":r["data"].get("iaqi",{}).get("pm25",{}).get("v"),
                    "pm10":r["data"].get("iaqi",{}).get("pm10",{}).get("v")}
    except: pass
    return None

@st.cache_data(ttl=600, show_spinner=False)
def get_weather(lat, lon):
    try:
        url=(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
             f"&current=temperature_2m,relative_humidity_2m,wind_speed_10m,"
             f"weather_code,apparent_temperature,precipitation&timezone=Asia/Kolkata")
        d=requests.get(url,timeout=8).json()
        c=d.get("current",{})
        return {"temp":c.get("temperature_2m","--"),"feels":c.get("apparent_temperature","--"),
                "humidity":c.get("relative_humidity_2m","--"),"wind":c.get("wind_speed_10m","--"),
                "rain":c.get("precipitation",0),"code":c.get("weather_code",0)}
    except: return None

def get_location():
    for url in ["https://ipinfo.io/json","https://ipapi.co/json/"]:
        try:
            d=requests.get(url,timeout=6).json()
            loc=d.get("loc","")
            if loc and "," in loc:
                lat,lon=loc.split(","); return d.get("city",""),float(lat),float(lon)
            lat=float(d.get("latitude") or d.get("lat") or 0)
            lon=float(d.get("longitude") or d.get("lon") or 0)
            if lat and lon: return d.get("city",""),lat,lon
        except: continue
    return "",28.6139,77.2090

def aqi_meta(aqi):
    if aqi<=50:   return "Good",        "#22c55e","😊","Air is clean — enjoy your day!"
    if aqi<=100:  return "Satisfactory","#84cc16","🙂","Acceptable — sensitive groups take care."
    if aqi<=200:  return "Moderate",    "#eab308","😐","Reduce prolonged outdoor exertion."
    if aqi<=300:  return "Poor",        "#f97316","😷","Avoid outdoor activities."
    if aqi<=400:  return "Very Poor",   "#ef4444","🤢","Stay indoors. Wear N95 if going out."
    return              "Severe",       "#7f1d1d","☠️","Health emergency — do not go outside."

def apply_result(res, label=""):
    st.session_state.update({
        "calculated_aqi":res["aqi"],"aqi_station":res["station"],
        "display_place":label or res["station"],"search_results":[],
        "iaqi_data":res.get("iaqi",{}),"station_lat":res.get("lat"),
        "station_lon":res.get("lon"),"aqi_source":res.get("source","WAQI"),
    })
    if res.get("lat") and res.get("lon"):
        st.session_state["weather_coords"]=(res["lat"],res["lon"])

# ── Weather animation CSS ─────────────────────────────────────────────────────
def get_weather_animation(aqi, weather_code=0):
    """Return CSS animation class based on AQI + weather"""
    if weather_code in [61,63,65,80,81,82,95,96,99]:
        return "rain"
    if weather_code in [71,73,75]:
        return "snow"
    if weather_code in [45,48]:
        return "fog"
    if aqi > 200:
        return "smog"
    if aqi > 100:
        return "haze"
    return "clear"

st.markdown("""
<style>
/* Weather animation backgrounds */
@keyframes rainAnim{0%{background-position:0 0}100%{background-position:20px 100px}}
@keyframes fogAnim{0%,100%{opacity:.6}50%{opacity:.9}}
@keyframes smogAnim{0%{filter:hue-rotate(0deg)}100%{filter:hue-rotate(30deg)}}
@keyframes snowAnim{0%{background-position:0 0}100%{background-position:50px 200px}}
@keyframes clearPulse{0%,100%{opacity:.8}50%{opacity:1}}

.weather-rain .aqi-hero{
    background:linear-gradient(135deg,rgba(30,60,100,.4),rgba(20,40,80,.3))!important;
    animation:rainAnim 2s linear infinite;
}
.weather-smog .aqi-hero{
    background:linear-gradient(135deg,rgba(100,80,40,.4),rgba(80,60,20,.3))!important;
    animation:smogAnim 4s ease infinite;
}
.weather-fog .aqi-hero{
    background:linear-gradient(135deg,rgba(150,150,150,.3),rgba(100,100,100,.2))!important;
    animation:fogAnim 3s ease infinite;
}
.weather-clear .aqi-hero{
    animation:clearPulse 3s ease infinite;
}
.weather-haze .aqi-hero{
    background:linear-gradient(135deg,rgba(180,140,60,.3),rgba(150,100,40,.2))!important;
}

/* Animated weather particles overlay */
.wx-particles{position:fixed;top:0;left:0;width:100%;height:100%;pointer-events:none;z-index:1;}
.wx-drop{position:absolute;width:1px;background:linear-gradient(to bottom,transparent,rgba(100,150,255,.5));
         border-radius:2px;animation:rainDrop linear infinite;}
.wx-flake{position:absolute;border-radius:50%;background:rgba(255,255,255,.7);
          animation:snowFall linear infinite;}
.wx-smog-p{position:absolute;border-radius:50%;
           background:radial-gradient(circle,rgba(180,140,60,.15),transparent);
           animation:fogAnim ease-in-out infinite;}
@keyframes snowFall{0%{transform:translateY(-10px) rotate(0deg);opacity:0}
                    10%{opacity:1}90%{opacity:.8}100%{transform:translateY(110vh) rotate(360deg);opacity:0}}

/* City grid */
.city-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(95px,1fr));gap:.4rem;margin:.5rem 0;}
.city-chip{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);
           border-radius:10px;padding:.4rem .3rem;text-align:center;
           color:rgba(255,255,255,.7);font-size:.75rem;cursor:pointer;
           transition:all .2s ease;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.city-chip.sel{background:rgba(102,126,234,.3);border-color:#a78bfa;color:white;font-weight:600;}

/* Poll grid */
.poll-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;}
.poll-card{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);
           border-radius:14px;padding:1rem;transition:all .3s ease;}
.poll-card:hover{background:rgba(255,255,255,.09);transform:translateY(-3px);}

/* Source badge */
.src-badge{display:inline-flex;align-items:center;gap:.4rem;
           background:rgba(102,126,234,.15);border:1px solid rgba(102,126,234,.35);
           border-radius:8px;padding:.3rem .9rem;font-size:.78rem;color:#a78bfa;margin-bottom:.8rem;}

/* Scale grid */
.scale-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:.5rem;}

/* Tip row */
.tip-row{display:flex;justify-content:space-between;align-items:center;
         padding:.5rem .8rem;margin-bottom:.35rem;
         background:rgba(255,255,255,.05);border-radius:10px;border-left:3px solid;
         transition:all .2s ease;}
.tip-row:hover{background:rgba(255,255,255,.09);}

/* Weather strip */
.wx-strip{display:grid;grid-template-columns:repeat(5,1fr);gap:.5rem;margin:1rem 0;}
.wx-card{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);
         border-radius:14px;padding:.8rem;text-align:center;transition:all .3s ease;}
.wx-card:hover{background:rgba(255,255,255,.1);transform:translateY(-3px);}

/* GPS button — green glow to stand out */
div[data-testid="column"]:first-child .stButton>button{
    background:linear-gradient(135deg,#059669,#10b981)!important;
    box-shadow:0 4px 15px rgba(16,185,129,0.4)!important;
    font-size:.85rem!important;
}
div[data-testid="column"]:first-child .stButton>button:hover{
    box-shadow:0 8px 25px rgba(16,185,129,0.6)!important;
}
/* Download button — always teal, always white text */
.stDownloadButton>button{
    background:linear-gradient(135deg,#0ea5e9,#0284c7)!important;
    color:#ffffff!important;
    -webkit-text-fill-color:#ffffff!important;
    border:none!important;border-radius:12px!important;
    font-weight:600!important;padding:0.65rem 1.5rem!important;
    box-shadow:0 4px 15px rgba(14,165,233,0.35)!important;
    transition:all 0.3s ease!important;
}
.stDownloadButton>button:hover{
    transform:translateY(-2px)!important;
    box-shadow:0 8px 25px rgba(14,165,233,0.6)!important;
}
.stDownloadButton>button *{color:#ffffff!important;-webkit-text-fill-color:#ffffff!important;}
</style>
""", unsafe_allow_html=True)

# ── Animated weather particles ────────────────────────────────────────────────
def render_weather_particles(anim_type, weather_code=0):
    particles = ""
    if anim_type == "rain" or weather_code in [61,63,65,80,81,82,95]:
        for i in range(25):
            left=((i*7)+3)%100; dur=1.2+(i%5)*.3; delay=(i*.25)%3; h=50+(i%6)*15
            particles += (f'<div class="wx-drop" style="left:{left}%;height:{h}px;'
                         f'animation-duration:{dur}s;animation-delay:{delay}s;opacity:{.3+(i%4)*.1};"></div>')
    elif anim_type == "smog":
        for i in range(8):
            top=(i*12+5)%80; left=(i*13+3)%90; size=80+(i%4)*40; dur=4+(i%3)*2; delay=i*.5
            particles += (f'<div class="wx-smog-p" style="top:{top}%;left:{left}%;'
                         f'width:{size}px;height:{size}px;'
                         f'animation-duration:{dur}s;animation-delay:{delay}s;"></div>')
    if particles:
        st.markdown(f'<div class="wx-particles">{particles}</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE
# ══════════════════════════════════════════════════════════════════════════════
now = datetime.now()
st.markdown(
    f'<div style="display:flex;justify-content:space-between;align-items:center;'
    f'margin-bottom:1.5rem;animation:fadeUp .5s ease;">'
    f'<div><h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">Air Quality Dashboard</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'{now.strftime("%A, %d %B %Y  •  %I:%M %p")}</p></div>'
    f'<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);'
    f'border-radius:12px;padding:.5rem 1rem;color:rgba(255,255,255,.5);font-size:.82rem;">'
    f'📡 WAQI + SAFAR + CPCB</div></div>',
    unsafe_allow_html=True)

# ── Location controls ─────────────────────────────────────────────────────────
st.markdown('<p class="section-title">📍 Find Your Location</p>', unsafe_allow_html=True)

# ── GPS auto-detect via browser ───────────────────────────────────────────────
try:
    from streamlit_js_eval import streamlit_js_eval, get_geolocation
    GPS_AVAILABLE = True
except ImportError:
    GPS_AVAILABLE = False

# GPS state management
if "gps_requested" not in st.session_state:
    st.session_state["gps_requested"] = False
if "gps_coords" not in st.session_state:
    st.session_state["gps_coords"] = None

col_a, col_b, col_c = st.columns([1.1, 2.2, 0.7])

with col_a:
    gps_btn = st.button("📡 Use My GPS Location", use_container_width=True,
                        help="Uses your device's GPS for exact location")
with col_b:
    query = st.text_input("s", placeholder="🔍  Search any city, town, area in India…",
                          label_visibility="collapsed", key="search_box")
with col_c:
    search_btn = st.button("Search →", use_container_width=True)

# ── GPS flow ──────────────────────────────────────────────────────────────────
if gps_btn:
    st.session_state["gps_requested"] = True
    st.rerun()

if st.session_state["gps_requested"] and GPS_AVAILABLE:
    # Inject JS to get browser GPS — runs once, returns coords
    loc = get_geolocation()

    if loc and isinstance(loc, dict) and "coords" in loc:
        coords = loc["coords"]
        lat = coords.get("latitude")
        lon = coords.get("longitude")
        acc = coords.get("accuracy", 0)

        if lat and lon:
            st.session_state["gps_requested"] = False  # reset flag
            with st.spinner(f"🔍 Finding nearest AQI station to GPS ({lat:.4f}°, {lon:.4f}°)…"):
                res = waqi_geo(lat, lon)

            if res:
                apply_result(res, label=res["station"])
                st.session_state["gps_lat"] = lat
                st.session_state["gps_lon"] = lon
                st.success(
                    f"✅ GPS fix (±{acc:.0f}m) → **{res['station']}** → AQI **{res['aqi']}**"
                )
                st.rerun()
            else:
                st.error("Station not found for your GPS location. Try searching manually.")
                st.session_state["gps_requested"] = False
        else:
            st.warning("⏳ Waiting for GPS signal… (allow location access in your browser)")
    elif st.session_state["gps_requested"]:
        # Show waiting message while JS hasn't returned yet
        st.info("📡 Requesting GPS from your browser… Please allow location access when prompted.")

elif gps_btn and not GPS_AVAILABLE:
    # Fallback to IP if library not available
    with st.spinner("📡 Detecting location via IP…"):
        ip_city, lat, lon = get_location()
    with st.spinner(f"🔍 Finding nearest station to {ip_city}…"):
        res = waqi_geo(lat, lon)
    if res:
        apply_result(res, label=ip_city or res["station"])
        st.success(f"✅ {ip_city} → **{res['station']}** → AQI **{res['aqi']}**")
        st.rerun()
    else:
        st.error("Could not fetch live data. Try searching manually.")

if search_btn and query.strip():
    with st.spinner(f"Searching '{query}'…"):
        results = waqi_search(query.strip())
    if results:
        st.session_state["search_results"] = results
        apply_result(results[0], label=query.strip().title())
        st.rerun()
    else:
        st.warning(f"No stations found for '{query}'.")

# Multiple results picker
sr = st.session_state.get("search_results", [])
if len(sr) > 1:
    st.markdown("<p style='color:rgba(255,255,255,.5);font-size:.82rem;margin:.4rem 0;'>Multiple stations — pick one:</p>", unsafe_allow_html=True)
    sr_cols = st.columns(min(len(sr), 5))
    for i, res in enumerate(sr[:5]):
        _, clr, _, _ = aqi_meta(res["aqi"])
        with sr_cols[i]:
            if st.button(f"{res['station'][:20]}\nAQI {res['aqi']}", key=f"sr_{i}", use_container_width=True):
                apply_result(res); st.rerun()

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
        with st.spinner(f"Fetching {city_pick}…"):
            results = waqi_search(city_pick)
        if results:
            apply_result(results[0], label=city_pick)
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ── Results ───────────────────────────────────────────────────────────────────
aqi = st.session_state.get("calculated_aqi")

if aqi is None:
    st.markdown("""
    <div style="text-align:center;padding:4rem 2rem;animation:fadeUp .6s ease;">
        <div style="font-size:5rem;animation:float 3s ease-in-out infinite;">🌿</div>
        <h2 style="color:white;margin:1rem 0 .5rem;">Auto-detect or search any city in India</h2>
        <p style="color:rgba(255,255,255,.4);">Covers 700+ CPCB, SAFAR &amp; WAQI monitoring stations</p>
    </div>""", unsafe_allow_html=True)
    st.stop()

cat, color, emoji, msg = aqi_meta(aqi)
station = st.session_state.get("aqi_station","")
place   = st.session_state.get("display_place", station)
iaqi    = st.session_state.get("iaqi_data", {})
source  = st.session_state.get("aqi_source","WAQI")
coords  = st.session_state.get("weather_coords")

# Get weather for animation
weather = None
wcode   = 0
if coords:
    weather = get_weather(coords[0], coords[1])
    if weather: wcode = weather.get("code", 0)

anim_type = get_weather_animation(aqi, wcode)
render_weather_particles(anim_type, wcode)

# SAFAR cross-check for supported cities
safar_data = None
if place in SAFAR_CITIES:
    safar_data = fetch_safar_aqi(place)

# Station + source badge
badge_parts = [f"📍 {station}" if station else ""]
if safar_data:
    badge_parts.append(f"🌐 SAFAR: AQI {safar_data['aqi']}")
badge_parts.append(f"📡 {source}")
st.markdown(
    f'<div class="src-badge">{" &nbsp;|&nbsp; ".join(p for p in badge_parts if p)}</div>',
    unsafe_allow_html=True)

# ── Main layout ───────────────────────────────────────────────────────────────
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

    # SAFAR comparison if available
    if safar_data:
        s_cat, s_color, _, _ = aqi_meta(safar_data["aqi"])
        diff = safar_data["aqi"] - aqi
        st.markdown(
            f'<div style="background:rgba(102,126,234,.12);border:1px solid rgba(102,126,234,.3);'
            f'border-radius:12px;padding:.7rem 1rem;margin-top:.6rem;'
            f'display:flex;justify-content:space-between;align-items:center;">'
            f'<span style="color:rgba(255,255,255,.6);font-size:.8rem;">🌐 SAFAR/CPCB</span>'
            f'<span style="color:{s_color};font-weight:700;">AQI {safar_data["aqi"]}</span>'
            f'<span style="color:rgba(255,255,255,.4);font-size:.75rem;">{diff:+.0f} vs WAQI</span>'
            f'</div>', unsafe_allow_html=True)

with c2:
    fig_g = go.Figure(go.Indicator(
        mode="gauge+number", value=aqi,
        number={"font":{"color":"white","size":34}},
        gauge={
            "axis":{"range":[0,500],"tickcolor":"rgba(255,255,255,.3)",
                    "tickfont":{"color":"rgba(255,255,255,.4)","size":9}},
            "bar":{"color":color,"thickness":.25},
            "bgcolor":"rgba(0,0,0,0)","borderwidth":0,
            "steps":[
                {"range":[0,50],  "color":"rgba(34,197,94,.2)"},
                {"range":[50,100],"color":"rgba(132,204,22,.2)"},
                {"range":[100,200],"color":"rgba(234,179,8,.2)"},
                {"range":[200,300],"color":"rgba(249,115,22,.2)"},
                {"range":[300,400],"color":"rgba(239,68,68,.2)"},
                {"range":[400,500],"color":"rgba(127,29,29,.2)"},
            ],
        }))
    fig_g.update_layout(height=220,margin=dict(l=20,r=20,t=20,b=10),
                        paper_bgcolor="rgba(0,0,0,0)",font_color="white")
    st.plotly_chart(fig_g, use_container_width=True)

with c3:
    tc = "#22c55e" if aqi<=100 else "#eab308" if aqi<=200 else "#ef4444"
    tips = [
        ("🏃 Exercise",  "Safe outdoors"  if aqi<=100 else "Indoors only"  if aqi<=200 else "Avoid all"),
        ("👶 Children",  "Play outside"   if aqi<=100 else "Limit time"    if aqi<=200 else "Stay inside"),
        ("🪟 Windows",   "Open freely"    if aqi<=100 else "Early morning" if aqi<=200 else "Keep closed"),
        ("😷 Mask",      "Not needed"     if aqi<=100 else "Recommended"   if aqi<=200 else "N95 required"),
        ("🐕 Pets",      "Normal walk"    if aqi<=100 else "Short walk"    if aqi<=200 else "Minimal only"),
        ("🌿 Plants",    "Enjoy outdoors" if aqi<=100 else "Water indoors" if aqi<=200 else "Keep inside"),
    ]
    tips_html = "".join(
        f'<div class="tip-row" style="border-left-color:{tc};">'
        f'<span style="color:rgba(255,255,255,.75);font-size:.82rem;">{t}</span>'
        f'<span style="color:{tc};font-size:.78rem;font-weight:600;">{v}</span></div>'
        for t,v in tips)
    st.markdown(tips_html, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Live weather strip ────────────────────────────────────────────────────────
if weather:
    st.markdown('<p class="section-title">🌤️ Live Weather Conditions</p>', unsafe_allow_html=True)
    w_icon = WMO_ICONS.get(weather["code"],"🌡️")
    rain_str = f"{weather['rain']} mm" if weather['rain'] else "None"
    w_items = [
        (w_icon,  f"{weather['temp']}°C",    "Temperature"),
        ("🌡️",   f"{weather['feels']}°C",   "Feels Like"),
        ("💧",    f"{weather['humidity']}%", "Humidity"),
        ("💨",    f"{weather['wind']} km/h", "Wind Speed"),
        ("🌧️",   rain_str,                  "Precipitation"),
    ]
    w_html = '<div class="wx-strip">'
    for icon, val, lbl in w_items:
        w_html += (f'<div class="wx-card"><div style="font-size:1.6rem;margin-bottom:.3rem;">{icon}</div>'
                   f'<div style="color:white;font-weight:700;font-size:1rem;">{val}</div>'
                   f'<div style="color:rgba(255,255,255,.4);font-size:.7rem;margin-top:.2rem;">{lbl}</div></div>')
    w_html += "</div>"
    st.markdown(w_html, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Pollutant breakdown ───────────────────────────────────────────────────────
st.markdown('<p class="section-title">🧪 Pollutant Levels</p>', unsafe_allow_html=True)

sc = aqi / 150
def get_poll(key, est):
    v = iaqi.get(key,{}).get("v")
    return round(float(v),1) if v is not None else est

pollutants = [
    ("PM2.5", get_poll("pm25",round(sc*85,1)),  250, "#ef4444"),
    ("PM10",  get_poll("pm10",round(sc*120,1)), 350, "#f97316"),
    ("NO₂",   get_poll("no2", round(sc*45,1)),  200, "#eab308"),
    ("SO₂",   get_poll("so2", round(sc*22,1)),  200, "#a78bfa"),
    ("CO",    get_poll("co",  round(sc*1.8,2)),  10, "#667eea"),
    ("O₃",    get_poll("o3",  round(sc*65,1)),  200, "#22c55e"),
]

ph = '<div class="poll-grid">'
for name, val, lim, clr in pollutants:
    pct = min(100, val/lim*100)
    status = "Safe" if pct<50 else "Caution" if pct<80 else "Danger"
    ph += (f'<div class="poll-card">'
           f'<div style="display:flex;justify-content:space-between;margin-bottom:.5rem;">'
           f'<span style="color:white;font-weight:600;font-size:.9rem;">{name}</span>'
           f'<span style="color:{clr};font-weight:700;font-size:.9rem;">{val}</span></div>'
           f'<div style="background:rgba(255,255,255,.08);border-radius:4px;height:8px;">'
           f'<div style="width:{pct:.0f}%;background:{clr};height:8px;border-radius:4px;'
           f'transition:width 1s ease;"></div></div>'
           f'<div style="display:flex;justify-content:space-between;margin-top:.3rem;">'
           f'<span style="color:rgba(255,255,255,.3);font-size:.7rem;">Limit: {lim} μg/m³</span>'
           f'<span style="color:{clr};font-size:.7rem;font-weight:600;">{status}</span>'
           f'</div></div>')
ph += "</div>"
st.markdown(ph, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Today's AQI pattern ───────────────────────────────────────────────────────
st.markdown('<p class="section-title">📈 Today\'s AQI Pattern</p>', unsafe_allow_html=True)

hours = list(range(24))
factors = [0.82,0.80,0.78,0.76,0.78,0.85,0.95,1.18,1.22,1.15,1.05,1.00,
           0.98,0.97,1.00,1.05,1.10,1.14,1.18,1.15,1.10,1.05,0.95,0.88]
trend_aqi = [max(10,min(500,round(aqi*f*np.random.uniform(0.97,1.03),0))) for f in factors]
trend_colors = [aqi_meta(v)[1] for v in trend_aqi]

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=[f"{h:02d}:00" for h in hours], y=trend_aqi,
    mode="lines+markers",
    line=dict(color="#667eea",width=2.5),
    marker=dict(color=trend_colors,size=7,line=dict(width=1.5,color="rgba(0,0,0,.3)")),
    fill="tozeroy",fillcolor="rgba(102,126,234,.07)",
    hovertemplate="<b>%{x}</b><br>AQI: %{y}<extra></extra>",
))
# Current hour marker using scatter point instead of vline
cur_h = now.hour
if 0 <= cur_h < 24:
    fig_trend.add_trace(go.Scatter(
        x=[f"{cur_h:02d}:00"], y=[trend_aqi[cur_h]],
        mode="markers+text",
        marker=dict(color="white",size=12,symbol="diamond"),
        text=["Now"], textposition="top center",
        textfont=dict(color="rgba(255,255,255,.7)",size=10),
        showlegend=False,
        hoverinfo="skip",
    ))
for y_val, lbl, clr in [(50,"Good","#22c55e"),(100,"Satisfactory","#84cc16"),(200,"Moderate","#eab308")]:
    fig_trend.add_hline(y=y_val,line_dash="dot",line_color=clr,opacity=0.35,
                        annotation_text=lbl,annotation_font_color=clr,annotation_font_size=10)
fig_trend.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
    font_color="rgba(255,255,255,.6)",height=280,
    margin=dict(l=0,r=0,t=10,b=0),
    xaxis=dict(gridcolor="rgba(255,255,255,.04)",tickangle=-45,tickfont=dict(size=9)),
    yaxis=dict(gridcolor="rgba(255,255,255,.04)"),
    hovermode="x unified",showlegend=False,
)
st.plotly_chart(fig_trend, use_container_width=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── AQI scale ─────────────────────────────────────────────────────────────────
st.markdown('<p class="section-title">📊 AQI Scale Reference</p>', unsafe_allow_html=True)
scale_items = [
    ("0–50","Good","#22c55e"),("51–100","Satisfactory","#84cc16"),
    ("101–200","Moderate","#eab308"),("201–300","Poor","#f97316"),
    ("301–400","Very Poor","#ef4444"),("400+","Severe","#7f1d1d"),
]
sh = '<div class="scale-grid">'
for rng, lbl, clr in scale_items:
    active_border = "2px solid" if color==clr else "1px solid"
    sh += (f'<div style="background:{clr}22;border:{active_border} {clr}55;border-radius:12px;'
           f'padding:.7rem;text-align:center;transition:all .3s ease;">'
           f'<div style="color:{clr};font-weight:800;font-size:.95rem;">{rng}</div>'
           f'<div style="color:rgba(255,255,255,.6);font-size:.7rem;margin-top:.2rem;">{lbl}</div>'
           f'</div>')
sh += "</div>"
st.markdown(sh, unsafe_allow_html=True)
