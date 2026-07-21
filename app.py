"""
BreatheSafe — Air Quality Intelligence Platform
High-Tech UI with Glassmorphism & Neon Effects
"""
import streamlit as st
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="BreatheSafe - AI Air Quality Platform",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Apply high-tech theme
from styles.hightech_theme import apply_hightech_theme
apply_hightech_theme()

from utils.auth import init_auth_db, authenticate_user, create_user, logout_user

# ══════════════════════════════════════════════════════════════════════════════
# GLOBAL CSS + WEATHER ANIMATIONS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}
html,body,[class*="css"]{font-family:'Inter',sans-serif;}

/* ── Hide Streamlit chrome ── */
#MainMenu,footer,header{visibility:hidden;}
[data-testid="stSidebar"]{display:none;}
.block-container{padding:0!important;max-width:100%!important;}

/* ── App background — animated weather gradient ── */
.stApp{
    background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);
    min-height:100vh;
    position:relative;
    overflow-x:hidden;
}

/* ── Floating weather particles ── */
.stApp::before{
    content:'';
    position:fixed;
    top:0;left:0;right:0;bottom:0;
    background:
        radial-gradient(circle at 20% 20%, rgba(102,126,234,0.15) 0%, transparent 50%),
        radial-gradient(circle at 80% 80%, rgba(167,139,250,0.1) 0%, transparent 50%),
        radial-gradient(circle at 50% 50%, rgba(118,75,162,0.08) 0%, transparent 70%);
    animation:bgPulse 8s ease-in-out infinite;
    pointer-events:none;
    z-index:0;
}

/* ── Scrollbar ── */
::-webkit-scrollbar{width:5px;}
::-webkit-scrollbar-track{background:rgba(255,255,255,0.03);}
::-webkit-scrollbar-thumb{background:linear-gradient(#667eea,#a78bfa);border-radius:3px;}

/* ══ KEYFRAMES ══ */
@keyframes fadeUp   {from{opacity:0;transform:translateY(28px);}to{opacity:1;transform:translateY(0);}}
@keyframes fadeIn   {from{opacity:0;}to{opacity:1;}}
@keyframes float    {0%,100%{transform:translateY(0);}50%{transform:translateY(-14px);}}
@keyframes pulse    {0%,100%{transform:scale(1);}50%{transform:scale(1.06);}}
@keyframes bgPulse  {0%,100%{opacity:1;}50%{opacity:0.6;}}
@keyframes rainDrop {0%{transform:translateY(-100px);opacity:0;}80%{opacity:1;}100%{transform:translateY(110vh);opacity:0;}}
@keyframes cloudDrift{0%{transform:translateX(-120px);}100%{transform:translateX(110vw);}}
@keyframes starTwinkle{0%,100%{opacity:0.2;transform:scale(1);}50%{opacity:1;transform:scale(1.4);}}
@keyframes shimmer  {0%{background-position:-200% 0;}100%{background-position:200% 0;}}
@keyframes spin     {from{transform:rotate(0deg);}to{transform:rotate(360deg);}}
@keyframes glow     {0%,100%{box-shadow:0 0 20px rgba(102,126,234,0.4);}50%{box-shadow:0 0 50px rgba(102,126,234,0.9);}}

/* ══ WEATHER PARTICLES (CSS only, no JS) ══ */
.rain-container{
    position:fixed;top:0;left:0;width:100%;height:100%;
    pointer-events:none;z-index:1;overflow:hidden;
}
.raindrop{
    position:absolute;top:-10px;
    width:1.5px;border-radius:2px;
    background:linear-gradient(to bottom,transparent,rgba(102,126,234,0.6));
    animation:rainDrop linear infinite;
}
.star{
    position:absolute;border-radius:50%;
    background:white;
    animation:starTwinkle ease-in-out infinite;
}

/* ══ NAVBAR ══ */
.navbar{
    position:sticky;top:0;z-index:999;
    background:rgba(10,8,30,0.88);
    backdrop-filter:blur(24px);
    -webkit-backdrop-filter:blur(24px);
    border-bottom:1px solid rgba(255,255,255,0.07);
    padding:0.75rem 2rem;
    display:flex;align-items:center;justify-content:space-between;
    animation:fadeIn 0.4s ease;
}
.navbar-brand{
    font-size:1.4rem;font-weight:800;letter-spacing:-0.5px;
    background:linear-gradient(135deg,#667eea,#a78bfa);
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
}
.nav-item{
    padding:0.45rem 1rem;border-radius:10px;
    font-size:0.85rem;font-weight:500;color:rgba(255,255,255,0.6);
    transition:all 0.25s ease;border:1px solid transparent;
}
.nav-item.active{
    color:white;font-weight:600;
    background:rgba(102,126,234,0.2);
    border-color:rgba(102,126,234,0.45);
}
.nav-avatar{
    width:34px;height:34px;border-radius:50%;
    background:linear-gradient(135deg,#667eea,#764ba2);
    display:inline-flex;align-items:center;justify-content:center;
    font-weight:700;font-size:0.88rem;color:white;
    box-shadow:0 0 12px rgba(102,126,234,0.5);
}

/* ══ PAGE WRAPPER ══ */
.page-wrapper{
    padding:2rem 2.5rem;
    animation:fadeUp 0.45s ease;
    position:relative;z-index:2;
}

/* ══ CARDS ══ */
.glass{
    background:rgba(255,255,255,0.05);
    backdrop-filter:blur(12px);
    border:1px solid rgba(255,255,255,0.09);
    border-radius:20px;padding:1.5rem;
    transition:all 0.3s ease;
}
.glass:hover{background:rgba(255,255,255,0.08);border-color:rgba(102,126,234,0.3);}

/* ══ METRIC TILE ══ */
.metric-tile{
    background:rgba(255,255,255,0.06);
    border:1px solid rgba(255,255,255,0.09);
    border-radius:16px;padding:1.2rem;
    text-align:center;transition:all 0.3s ease;
}
.metric-tile:hover{background:rgba(255,255,255,0.1);transform:translateY(-3px);}
.metric-tile .val{font-size:2rem;font-weight:800;color:white;}
.metric-tile .lbl{font-size:0.78rem;color:rgba(255,255,255,0.45);margin-top:0.2rem;}

/* ══ SECTION TITLE ══ */
.section-title{
    font-size:1.3rem;font-weight:700;color:white;
    margin-bottom:1.2rem;display:flex;align-items:center;gap:0.6rem;
}
.section-title::after{
    content:'';flex:1;height:1px;
    background:linear-gradient(90deg,rgba(102,126,234,0.5),transparent);
}

/* ══ STREAMLIT WIDGET OVERRIDES ══ */
/* Regular buttons — purple gradient, white text */
.stButton>button,
.stButton>button:focus,
.stButton>button:active{
    background:linear-gradient(135deg,#667eea,#764ba2)!important;
    color:#ffffff!important;
    -webkit-text-fill-color:#ffffff!important;
    border:none!important;
    border-radius:12px!important;font-weight:600!important;
    padding:0.65rem 1.5rem!important;font-size:0.9rem!important;
    transition:all 0.3s ease!important;
    box-shadow:0 4px 15px rgba(102,126,234,0.35)!important;
}
.stButton>button:hover{
    transform:translateY(-2px)!important;
    box-shadow:0 8px 25px rgba(102,126,234,0.6)!important;
}
/* Force white text on ALL children inside any button */
.stButton>button p,
.stButton>button span,
.stButton>button div,
.stButton>button *{
    color:#ffffff!important;
    -webkit-text-fill-color:#ffffff!important;
}
/* Download button — teal */
.stDownloadButton>button,
.stDownloadButton>button:focus,
.stDownloadButton>button:active{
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
.stDownloadButton>button p,
.stDownloadButton>button span,
.stDownloadButton>button div,
.stDownloadButton>button *{
    color:#ffffff!important;
    -webkit-text-fill-color:#ffffff!important;
}

/* ══ TEXT INPUTS — force visible dark bg + white text ══ */
/* Target every possible Streamlit input wrapper depth */
.stTextInput input,
.stTextInput>div input,
.stTextInput>div>div input,
.stTextInput>div>div>input,
input[type="text"],
input[type="password"],
input[type="email"],
input[type="search"],
[data-baseweb="input"] input,
[data-baseweb="base-input"] input {
    background: #1e1b4b !important;
    background-color: #1e1b4b !important;
    border: 1.5px solid rgba(167,139,250,0.35) !important;
    border-radius: 12px !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #a78bfa !important;
    padding: 0.75rem 1rem !important;
    font-size: 0.95rem !important;
    font-weight: 400 !important;
    transition: all 0.3s ease !important;
    box-shadow: inset 0 2px 8px rgba(0,0,0,0.3) !important;
}
.stTextInput input::placeholder,
.stTextInput>div>div>input::placeholder,
input[type="text"]::placeholder,
input[type="password"]::placeholder,
[data-baseweb="input"] input::placeholder {
    color: rgba(255,255,255,0.3) !important;
    -webkit-text-fill-color: rgba(255,255,255,0.3) !important;
}
.stTextInput input:focus,
.stTextInput>div>div>input:focus,
[data-baseweb="input"] input:focus {
    background: #2d2a6e !important;
    background-color: #2d2a6e !important;
    border-color: #a78bfa !important;
    box-shadow: 0 0 0 3px rgba(167,139,250,0.2),
                inset 0 2px 8px rgba(0,0,0,0.3) !important;
    outline: none !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
/* Input wrapper background */
[data-baseweb="input"],
[data-baseweb="base-input"],
.stTextInput>div>div {
    background: transparent !important;
    background-color: transparent !important;
}
/* Label */
.stTextInput label,
.stTextInput [data-testid="stWidgetLabel"] {
    color: rgba(255,255,255,0.75) !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
}

/* Selectbox */
.stSelectbox>div>div{
    background:rgba(255,255,255,0.08)!important;
    border:1.5px solid rgba(255,255,255,0.15)!important;
    border-radius:12px!important;color:white!important;
}
.stSelectbox label{color:rgba(255,255,255,0.7)!important;}

/* Number input */
.stNumberInput>div>div>input{
    background:rgba(255,255,255,0.08)!important;
    border:1.5px solid rgba(255,255,255,0.15)!important;
    border-radius:12px!important;color:white!important;
    caret-color:#a78bfa!important;
}
.stNumberInput label{color:rgba(255,255,255,0.7)!important;}

/* Slider */
.stSlider label{color:rgba(255,255,255,0.7)!important;}
.stSlider [data-testid="stTickBarMin"],
.stSlider [data-testid="stTickBarMax"]{color:rgba(255,255,255,0.4)!important;}

/* Checkbox */
.stCheckbox label{color:rgba(255,255,255,0.8)!important;}

/* Tabs */
.stTabs [data-baseweb="tab-list"]{
    background:rgba(255,255,255,0.05)!important;
    border-radius:14px!important;padding:0.4rem!important;
    gap:0.4rem!important;border:1px solid rgba(255,255,255,0.08)!important;
}
.stTabs [data-baseweb="tab"]{
    border-radius:10px!important;color:rgba(255,255,255,0.5)!important;
    font-weight:500!important;padding:0.6rem 1.4rem!important;
}
.stTabs [aria-selected="true"]{
    background:linear-gradient(135deg,#667eea,#764ba2)!important;
    color:white!important;
}

/* Metrics */
.stMetric{background:rgba(255,255,255,0.05)!important;border-radius:14px!important;padding:1rem!important;}
.stMetric label{color:rgba(255,255,255,0.55)!important;}
.stMetric [data-testid="stMetricValue"]{color:white!important;}
.stMetric [data-testid="stMetricDelta"]{color:#a78bfa!important;}

/* Alerts */
.stAlert{border-radius:14px!important;}
.stSuccess{background:rgba(34,197,94,0.12)!important;border:1px solid rgba(34,197,94,0.3)!important;}
.stWarning{background:rgba(234,179,8,0.12)!important;border:1px solid rgba(234,179,8,0.3)!important;}
.stError  {background:rgba(239,68,68,0.12)!important;border:1px solid rgba(239,68,68,0.3)!important;}
.stInfo   {background:rgba(102,126,234,0.12)!important;border:1px solid rgba(102,126,234,0.3)!important;}

/* Markdown text */
div[data-testid="stMarkdownContainer"] p{color:rgba(255,255,255,0.8);}

/* ══ LOGIN PAGE SPECIAL ══ */
.login-bg{
    position:fixed;top:0;left:0;width:100%;height:100%;
    background:linear-gradient(135deg,#0f0c29 0%,#1a1040 40%,#0d1b2a 100%);
    z-index:0;
}
.login-card{
    background:rgba(255,255,255,0.06);
    backdrop-filter:blur(30px);
    -webkit-backdrop-filter:blur(30px);
    border:1px solid rgba(255,255,255,0.12);
    border-radius:28px;
    padding:2.5rem 2rem;
    box-shadow:0 30px 80px rgba(0,0,0,0.5),
               inset 0 1px 0 rgba(255,255,255,0.1);
    animation:fadeUp 0.6s ease;
    position:relative;z-index:2;
}
.login-logo{
    text-align:center;margin-bottom:1.5rem;
}
.login-logo .icon{
    font-size:3.5rem;
    animation:float 3s ease-in-out infinite;
    display:block;margin-bottom:0.5rem;
}
.login-logo h1{
    font-size:2.2rem;font-weight:900;
    background:linear-gradient(135deg,#667eea,#a78bfa,#38bdf8);
    background-size:200% auto;
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    animation:shimmer 3s linear infinite;
}
.login-logo p{color:rgba(255,255,255,0.45);font-size:0.9rem;margin-top:0.3rem;}

/* Stars background for login */
.stars-bg{
    position:fixed;top:0;left:0;width:100%;height:100%;
    pointer-events:none;z-index:1;
}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
init_auth_db()
_defaults = {
    'authenticated': False,
    'username': None,
    'user_profile': {},
    'current_page': 'home',
    'calculated_aqi': None,
    'display_place': '',
    'aqi_station': '',
    'alert_threshold': 150,
    'station_lat': None,
    'station_lon': None,
    'weather_coords': None,
    'iaqi_data': {},
}
for k, v in _defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ══════════════════════════════════════════════════════════════════════════════
# WEATHER PARTICLES (rain + stars — pure HTML/CSS)
# ══════════════════════════════════════════════════════════════════════════════
def weather_particles():
    # 20 raindrops + 30 stars
    drops = ""
    for i in range(20):
        left  = (i * 5 + 3) % 100
        dur   = 1.5 + (i % 7) * 0.4
        delay = (i * 0.3) % 3
        h     = 60 + (i % 5) * 20
        drops += (f'<div class="raindrop" style="left:{left}%;height:{h}px;'
                  f'animation-duration:{dur}s;animation-delay:{delay}s;'
                  f'opacity:{0.3 + (i%4)*0.1};"></div>')

    stars = ""
    for i in range(35):
        top   = (i * 7 + 5) % 90
        left  = (i * 11 + 3) % 98
        size  = 1 + (i % 3)
        dur   = 2 + (i % 5)
        delay = (i * 0.4) % 4
        stars += (f'<div class="star" style="top:{top}%;left:{left}%;'
                  f'width:{size}px;height:{size}px;'
                  f'animation-duration:{dur}s;animation-delay:{delay}s;"></div>')

    st.markdown(
        f'<div class="rain-container">{drops}</div>'
        f'<div class="stars-bg">{stars}</div>',
        unsafe_allow_html=True,
    )

# ══════════════════════════════════════════════════════════════════════════════
# LOGIN PAGE
# ══════════════════════════════════════════════════════════════════════════════
def show_auth():
    weather_particles()

    st.markdown("""
    <div class="login-logo" style="margin-top:1.5rem;">
        <span class="icon">🌿</span>
        <h1>BreatheSafe</h1>
        <p>India's most comprehensive air quality intelligence platform</p>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_m, col_r = st.columns([1, 1.1, 1])
    with col_m:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        tab_login, tab_signup = st.tabs(["🔐  Login", "✨  Sign Up"])

        with tab_login:
            st.markdown("<br>", unsafe_allow_html=True)
            with st.form("login_form"):
                username = st.text_input("👤  Username", placeholder="Enter your username")
                password = st.text_input("🔒  Password", type="password", placeholder="Enter your password")
                st.markdown("<br>", unsafe_allow_html=True)
                submitted = st.form_submit_button("Login  →", use_container_width=True)
                if submitted:
                    if username and password:
                        ok, result = authenticate_user(username, password)
                        if ok:
                            profile = result  # dict with age, city, alert_threshold etc.
                            st.session_state.update({
                                'authenticated': True,
                                'username': profile['username'],
                                'user_profile': profile,
                                'alert_threshold': profile.get('alert_threshold', 150),
                                'display_place': profile.get('city', ''),
                            })
                            st.balloons()
                            st.rerun()
                        else:
                            st.error(f"❌ {result}")
                    else:
                        st.warning("Please fill in both fields")
            st.markdown("""
            <p style="text-align:center;color:rgba(255,255,255,.35);font-size:.78rem;margin-top:.5rem;">
            Demo: username <b style="color:#a78bfa">admin</b> / password <b style="color:#a78bfa">admin123</b>
            </p>""", unsafe_allow_html=True)

        with tab_signup:
            st.markdown("<br>", unsafe_allow_html=True)
            with st.form("signup_form"):
                col_a, col_b = st.columns(2)
                with col_a:
                    full_name = st.text_input("👤  Full Name", placeholder="Your full name")
                    username  = st.text_input("🆔  Username",  placeholder="Choose a username")
                    email     = st.text_input("📧  Email",     placeholder="your@email.com")
                with col_b:
                    password  = st.text_input("🔒  Password",  type="password", placeholder="Min 6 chars")
                    confirm   = st.text_input("🔒  Confirm",   type="password", placeholder="Repeat password")
                    home_city = st.selectbox("🏙️  Home City",
                        ["Mumbai","Delhi","Bengaluru","Chennai","Kolkata","Hyderabad",
                         "Pune","Ahmedabad","Jaipur","Lucknow","Other"])
                st.markdown("<br>", unsafe_allow_html=True)
                submitted = st.form_submit_button("Create Account  →", use_container_width=True)
                if submitted:
                    if not all([full_name, username, email, password, confirm]):
                        st.warning("Please fill in all fields")
                    elif password != confirm:
                        st.error("Passwords do not match")
                    elif len(password) < 6:
                        st.warning("Password must be at least 6 characters")
                    else:
                        ok, msg = create_user(username, password, email, full_name)
                        if ok:
                            st.success("✅ Account created! Please login.")
                        else:
                            st.error(f"❌ {msg}")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    for col, icon, val, lbl in [
        (c1, "🏙️", "700+", "CPCB Stations"),
        (c2, "📡", "Live",  "Real-time Data"),
        (c3, "🔮", "24H",   "Forecast"),
        (c4, "🔔", "Smart", "Alerts"),
    ]:
        with col:
            st.markdown(f"""
            <div class="metric-tile" style="animation:fadeUp 0.6s ease;">
                <div style="font-size:2rem;">{icon}</div>
                <div class="val">{val}</div>
                <div class="lbl">{lbl}</div>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# NAVBAR
# ══════════════════════════════════════════════════════════════════════════════
PAGES = {
    "home":      ("🏠", "Dashboard"),
    "compare":   ("🏙️", "Compare"),
    "forecast":  ("🔮", "Forecast"),
    "weekly":    ("📅", "Weekly"),
    "health":    ("🏥", "Health"),
    "scenarios": ("🔬", "What-If"),
    "alerts":    ("🔔", "Alerts"),
    "profile":   ("👤", "Profile"),
}

def show_navbar():
    current = st.session_state['current_page']
    uname   = (st.session_state.get('username') or "User").strip()
    avatar  = uname[0].upper()
    place   = (st.session_state.get('display_place') or '').strip()

    # Build nav items
    nav_items = ""
    for pid, (icon, label) in PAGES.items():
        cls = "active" if pid == current else ""
        nav_items += f'<span class="nav-item {cls}">{icon}&nbsp;{label}</span>'

    # Location badge (only if a place is set)
    loc_badge = (
        f'<span style="color:rgba(255,255,255,0.45);font-size:0.76rem;'
        f'background:rgba(255,255,255,0.06);border-radius:8px;'
        f'padding:0.28rem 0.7rem;border:1px solid rgba(255,255,255,0.1);">'
        f'📍 {place}</span>'
    ) if place else ""

    navbar_html = (
        '<div class="navbar">'
        '<div class="navbar-brand">🌿 BreatheSafe</div>'
        f'<div style="display:flex;align-items:center;gap:0.4rem;">{nav_items}</div>'
        f'<div style="display:flex;align-items:center;gap:0.7rem;">'
        f'{loc_badge}'
        f'<div class="nav-avatar">{avatar}</div>'
        f'<span style="color:rgba(255,255,255,0.8);font-size:0.85rem;font-weight:500;">{uname}</span>'
        f'</div>'
        '</div>'
    )
    st.markdown(navbar_html, unsafe_allow_html=True)

    # Functional nav buttons
    btn_cols = st.columns(len(PAGES) + 1)
    for idx, (pid, (icon, label)) in enumerate(PAGES.items()):
        with btn_cols[idx]:
            if st.button(f"{icon} {label}", key=f"nav_{pid}", use_container_width=True):
                st.session_state['current_page'] = pid
                st.rerun()
    with btn_cols[len(PAGES)]:
        if st.button("🚪 Logout", key="nav_logout", use_container_width=True):
            logout_user()
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# PAGE ROUTER
# ══════════════════════════════════════════════════════════════════════════════
def run_page(page_id: str):
    page_map = {
        "home":      "pages/home.py",
        "compare":   "pages/compare.py",
        "forecast":  "pages/forecast.py",
        "weekly":    "pages/weekly.py",
        "health":    "pages/health.py",
        "scenarios": "pages/scenarios.py",
        "alerts":    "pages/alerts.py",
        "profile":   "pages/profile.py",
    }
    path = page_map.get(page_id, "pages/home.py")
    base = os.path.dirname(os.path.abspath(__file__))
    full = os.path.join(base, path)
    with open(full, encoding="utf-8-sig") as f:   # utf-8-sig strips BOM automatically
        exec(f.read(), {"__name__": "__main__", "__file__": full})

# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state['authenticated']:
    show_auth()
else:
    weather_particles()
    show_navbar()
    st.markdown("<div class='page-wrapper'>", unsafe_allow_html=True)
    run_page(st.session_state['current_page'])
    st.markdown("</div>", unsafe_allow_html=True)
