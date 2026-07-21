# compare

"""
City Comparison Page — Live AQI comparison across multiple Indian cities
"""
import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

WAQI_TOKEN = "4d3d65b45c3cb9ce071a9164d95ee10f8397d76c"

PRESET_GROUPS = {
    "🏆 Top Metro Cities": ["Delhi","Mumbai","Bengaluru","Chennai","Kolkata","Hyderabad","Pune","Ahmedabad"],
    "🏔️ North India":      ["Delhi","Noida","Gurgaon","Lucknow","Kanpur","Agra","Varanasi","Chandigarh","Amritsar","Jaipur"],
    "🌊 West India":        ["Mumbai","Thane","Pune","Ahmedabad","Surat","Nagpur","Nashik","Vadodara"],
    "🌴 South India":       ["Bengaluru","Chennai","Hyderabad","Kochi","Coimbatore","Madurai","Visakhapatnam","Thiruvananthapuram"],
    "🌅 East India":        ["Kolkata","Patna","Bhubaneswar","Guwahati","Ranchi","Durgapur","Asansol"],
    "🌿 Clean Cities":      ["Shillong","Aizawl","Gangtok","Thiruvananthapuram","Kochi","Mysuru"],
    "🏭 Industrial Cities": ["Durgapur","Korba","Rourkela","Bokaro","Chandrapur","Talcher","Singrauli"],
}

ALL_CITIES = sorted([
    "Delhi","Mumbai","Bengaluru","Chennai","Kolkata","Hyderabad","Pune","Ahmedabad",
    "Jaipur","Lucknow","Kanpur","Agra","Varanasi","Prayagraj","Meerut","Noida",
    "Gurgaon","Faridabad","Ghaziabad","Chandigarh","Amritsar","Ludhiana","Jalandhar",
    "Thane","Navi Mumbai","Nashik","Nagpur","Aurangabad","Solapur","Kolhapur",
    "Surat","Vadodara","Rajkot","Gandhinagar","Bhavnagar","Jamnagar",
    "Bhopal","Indore","Jabalpur","Gwalior","Ujjain",
    "Patna","Gaya","Muzaffarpur","Bhagalpur",
    "Bhubaneswar","Cuttack","Rourkela","Sambalpur",
    "Guwahati","Silchar","Dibrugarh",
    "Ranchi","Jamshedpur","Dhanbad","Bokaro",
    "Raipur","Bhilai","Bilaspur","Korba",
    "Dehradun","Haridwar","Roorkee",
    "Kochi","Thiruvananthapuram","Kozhikode","Thrissur","Kollam",
    "Coimbatore","Madurai","Salem","Tiruchirappalli","Vellore","Tirunelveli",
    "Visakhapatnam","Vijayawada","Guntur","Tirupati","Rajahmundry",
    "Warangal","Nizamabad","Karimnagar",
    "Mysuru","Hubli","Mangaluru","Belagavi",
    "Shillong","Aizawl","Imphal","Agartala","Gangtok",
    "Jodhpur","Udaipur","Kota","Ajmer","Bikaner",
    "Panaji","Margao",
])

def aqi_meta(aqi):
    if aqi <= 50:   return "Good",        "#22c55e", "😊"
    if aqi <= 100:  return "Satisfactory","#84cc16", "🙂"
    if aqi <= 200:  return "Moderate",    "#eab308", "😐"
    if aqi <= 300:  return "Poor",        "#f97316", "😷"
    if aqi <= 400:  return "Very Poor",   "#ef4444", "🤢"
    return               "Severe",        "#7f1d1d", "☠️"

@st.cache_data(ttl=300, show_spinner=False)
def fetch_city_aqi(city: str):
    """
    Fetch live AQI for a city — picks the most representative station.
    Strategy: filter invalid (>500), then pick the median value station
    so we avoid outlier high/low readings.
    """
    try:
        r = requests.get(
            f"https://api.waqi.info/search/?token={WAQI_TOKEN}&keyword={city}",
            timeout=8).json()
        if r["status"] == "ok" and r["data"]:
            valid = []
            for item in r["data"]:
                try:
                    aqi = int(item.get("aqi", 0))
                except:
                    continue
                # Filter out invalid readings (999 = no data, 0 = missing)
                if 1 <= aqi <= 500:
                    geo = item.get("station", {}).get("geo", [None, None])
                    valid.append({
                        "city":    city,
                        "aqi":     aqi,
                        "station": item.get("station", {}).get("name", city),
                        "lat":     geo[0],
                        "lon":     geo[1],
                    })
            if valid:
                # Pick the station closest to the median AQI
                # This avoids outlier stations (e.g. industrial vs residential)
                aqi_values = [v["aqi"] for v in valid]
                median_aqi = sorted(aqi_values)[len(aqi_values) // 2]
                best = min(valid, key=lambda x: abs(x["aqi"] - median_aqi))
                return best
    except:
        pass
    return {"city": city, "aqi": None, "station": city, "lat": None, "lon": None}

def fetch_multiple(cities):
    results = []
    for city in cities:
        results.append(fetch_city_aqi(city))
    return [r for r in results if r["aqi"] is not None]

# ── Page ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.rank-card{
    background:rgba(255,255,255,.05);
    border:1px solid rgba(255,255,255,.09);
    border-radius:16px;padding:1rem 1.2rem;
    display:flex;align-items:center;gap:1rem;
    transition:all .3s ease;margin-bottom:.5rem;
}
.rank-card:hover{background:rgba(255,255,255,.09);transform:translateX(4px);}
.rank-num{
    width:36px;height:36px;border-radius:50%;
    display:flex;align-items:center;justify-content:center;
    font-weight:800;font-size:.9rem;flex-shrink:0;
}
.aqi-bar-bg{background:rgba(255,255,255,.08);border-radius:4px;height:8px;flex:1;}
.compare-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:.6rem;}
.city-compare-card{
    background:rgba(255,255,255,.05);border-radius:16px;
    padding:1.2rem;text-align:center;
    border:1px solid rgba(255,255,255,.09);
    transition:all .3s ease;
}
.city-compare-card:hover{background:rgba(255,255,255,.09);transform:translateY(-4px);}
</style>
""", unsafe_allow_html=True)

now = datetime.now()
st.markdown(
    '<div style="margin-bottom:1.5rem;">'
    '<h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">🏙️ City AQI Comparison</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'Live air quality comparison across Indian cities • {now.strftime("%d %B %Y %I:%M %p")}</p>'
    '</div>',
    unsafe_allow_html=True)

# ── Controls ──────────────────────────────────────────────────────────────────
st.markdown('<p class="section-title">⚙️ Select Cities to Compare</p>', unsafe_allow_html=True)

col_preset, col_custom = st.columns([1, 2])

with col_preset:
    preset = st.selectbox("Quick Groups", ["— custom selection —"] + list(PRESET_GROUPS.keys()),
                          label_visibility="collapsed", key="compare_preset")

with col_custom:
    if preset != "— custom selection —":
        default_cities = PRESET_GROUPS[preset]
    else:
        default_cities = st.session_state.get("compare_cities_default",
                         ["Delhi","Mumbai","Bengaluru","Chennai","Kolkata"])
    selected_cities = st.multiselect(
        "Cities", ALL_CITIES,
        default=default_cities,
        label_visibility="collapsed",
        key="compare_cities",
        max_selections=12,
        placeholder="Select up to 12 cities…"
    )

col_btn, col_info = st.columns([1, 3])
with col_btn:
    fetch_btn = st.button("🔄 Fetch Live AQI", use_container_width=True)
with col_info:
    st.markdown(
        '<p style="color:rgba(255,255,255,.4);font-size:.82rem;margin-top:.7rem;">'
        '⚡ Data cached for 5 minutes • Select up to 12 cities • Live from WAQI/CPCB</p>',
        unsafe_allow_html=True)

# ── Fetch data ────────────────────────────────────────────────────────────────
if fetch_btn and selected_cities:
    with st.spinner(f"Fetching live AQI for {len(selected_cities)} cities…"):
        data = fetch_multiple(selected_cities)
    st.session_state["compare_data"] = data
    st.session_state["compare_ts"] = now.strftime("%H:%M:%S")
    st.rerun()

# Auto-fetch on preset change
if preset != "— custom selection —" and "compare_data" not in st.session_state:
    with st.spinner(f"Loading {preset}…"):
        data = fetch_multiple(PRESET_GROUPS[preset])
    st.session_state["compare_data"] = data
    st.session_state["compare_ts"] = now.strftime("%H:%M:%S")

data = st.session_state.get("compare_data", [])
ts   = st.session_state.get("compare_ts", "")

if not data:
    st.markdown("""
    <div style="text-align:center;padding:4rem 2rem;">
        <div style="font-size:4rem;animation:float 3s ease-in-out infinite;">🏙️</div>
        <h2 style="color:white;margin:1rem 0 .5rem;">Select cities and click Fetch Live AQI</h2>
        <p style="color:rgba(255,255,255,.4);">Compare air quality across any Indian cities in real-time</p>
    </div>""", unsafe_allow_html=True)
    st.stop()

# Sort by AQI descending (worst first)
df = pd.DataFrame(data).sort_values("aqi", ascending=False).reset_index(drop=True)
df["cat"]   = df["aqi"].apply(lambda x: aqi_meta(x)[0])
df["color"] = df["aqi"].apply(lambda x: aqi_meta(x)[1])
df["emoji"] = df["aqi"].apply(lambda x: aqi_meta(x)[2])

# ── Summary stats ─────────────────────────────────────────────────────────────
st.markdown(
    f'<p style="color:rgba(255,255,255,.4);font-size:.78rem;margin-bottom:1rem;">'
    f'Last updated: {ts} &nbsp;•&nbsp; {len(df)} cities fetched</p>',
    unsafe_allow_html=True)

m1, m2, m3, m4, m5 = st.columns(5)
worst = df.iloc[0]
best  = df.iloc[-1]
avg   = df["aqi"].mean()
above200 = (df["aqi"] > 200).sum()
above100 = (df["aqi"] > 100).sum()

_, wc, _ = aqi_meta(worst["aqi"])
_, bc, _ = aqi_meta(best["aqi"])
_, ac, _ = aqi_meta(int(avg))

for col, icon, val, lbl, clr in [
    (m1, "🏆", f"{worst['city']}", f"Worst ({worst['aqi']})", wc),
    (m2, "🌿", f"{best['city']}",  f"Cleanest ({best['aqi']})", bc),
    (m3, "📊", f"{avg:.0f}",       "Average AQI", ac),
    (m4, "⚠️", f"{above200}",      "Cities > 200 (Poor)", "#f97316"),
    (m5, "🔴", f"{above100}",      "Cities > 100 (Moderate+)", "#eab308"),
]:
    with col:
        st.markdown(
            f'<div class="metric-tile">'
            f'<div style="font-size:1.4rem;">{icon}</div>'
            f'<div class="val" style="color:{clr};font-size:1.3rem;">{val}</div>'
            f'<div class="lbl">{lbl}</div>'
            f'</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📊 Bar Chart", "🏅 Rankings", "🗺️ Map View", "📋 Data Table"])

# ── Tab 1: Bar Chart ──────────────────────────────────────────────────────────
with tab1:
    st.markdown('<p class="section-title">📊 AQI Comparison Chart</p>', unsafe_allow_html=True)

    fig = go.Figure()
    for _, row in df.iterrows():
        fig.add_trace(go.Bar(
            x=[row["city"]], y=[row["aqi"]],
            marker_color=row["color"],
            marker_line=dict(width=0),
            text=[f"{row['emoji']} {row['aqi']}"],
            textposition="outside",
            textfont=dict(color="white", size=12, family="Inter"),
            showlegend=False,
            hovertemplate=(
                f"<b>{row['city']}</b><br>"
                f"AQI: {row['aqi']}<br>"
                f"Category: {row['cat']}<br>"
                f"Station: {row['station']}<extra></extra>"
            ),
        ))

    # AQI threshold lines
    for y_val, lbl, clr in [
        (50,  "Good",         "#22c55e"),
        (100, "Satisfactory", "#84cc16"),
        (200, "Moderate",     "#eab308"),
        (300, "Poor",         "#f97316"),
    ]:
        fig.add_hline(y=y_val, line_dash="dot", line_color=clr, opacity=0.4,
                      annotation_text=lbl, annotation_font_color=clr,
                      annotation_font_size=10, annotation_position="right")

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="rgba(255,255,255,.7)", height=460,
        margin=dict(l=0, r=60, t=30, b=0),
        xaxis=dict(gridcolor="rgba(255,255,255,.04)",
                   tickfont=dict(size=11, color="rgba(255,255,255,.8)"),
                   tickangle=-30),
        yaxis=dict(gridcolor="rgba(255,255,255,.06)",
                   tickfont=dict(color="rgba(255,255,255,.6)"),
                   title="AQI", title_font=dict(color="rgba(255,255,255,.5)")),
        bargap=0.3,
    )
    st.plotly_chart(fig, use_container_width=True)

    # Category distribution donut
    st.markdown('<p class="section-title">🥧 Category Distribution</p>', unsafe_allow_html=True)
    cat_counts = df["cat"].value_counts().reset_index()
    cat_counts.columns = ["Category", "Count"]
    cat_color_map = {
        "Good":"#22c55e","Satisfactory":"#84cc16","Moderate":"#eab308",
        "Poor":"#f97316","Very Poor":"#ef4444","Severe":"#7f1d1d"
    }
    fig_pie = go.Figure(go.Pie(
        labels=cat_counts["Category"],
        values=cat_counts["Count"],
        marker_colors=[cat_color_map.get(c,"#667eea") for c in cat_counts["Category"]],
        hole=0.55,
        textinfo="label+percent",
        textfont=dict(color="white", size=12),
        hovertemplate="<b>%{label}</b><br>%{value} cities<br>%{percent}<extra></extra>",
    ))
    fig_pie.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="rgba(255,255,255,.7)",
        height=320,
        margin=dict(l=0, r=0, t=10, b=0),
        showlegend=True,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="rgba(255,255,255,.7)")),
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# ── Tab 2: Rankings ───────────────────────────────────────────────────────────
with tab2:
    st.markdown('<p class="section-title">🏅 City Rankings</p>', unsafe_allow_html=True)

    col_worst, col_best = st.columns(2)

    with col_worst:
        st.markdown(
            '<p style="color:#ef4444;font-weight:700;font-size:1rem;margin-bottom:.8rem;">'
            '🔴 Most Polluted</p>', unsafe_allow_html=True)
        for i, row in df.iterrows():
            _, clr, emo = aqi_meta(row["aqi"])
            pct = min(100, row["aqi"] / 500 * 100)
            medal = "🥇" if i==0 else "🥈" if i==1 else "🥉" if i==2 else f"{i+1}"
            st.markdown(
                f'<div class="rank-card">'
                f'<div class="rank-num" style="background:{clr}33;color:{clr};">{medal}</div>'
                f'<div style="flex:1;">'
                f'<div style="display:flex;justify-content:space-between;margin-bottom:.3rem;">'
                f'<span style="color:white;font-weight:600;font-size:.9rem;">{row["city"]}</span>'
                f'<span style="color:{clr};font-weight:800;">{emo} {row["aqi"]}</span></div>'
                f'<div class="aqi-bar-bg">'
                f'<div style="width:{pct:.0f}%;background:{clr};height:8px;border-radius:4px;'
                f'transition:width .8s ease;"></div></div>'
                f'<div style="color:rgba(255,255,255,.35);font-size:.7rem;margin-top:.2rem;">{row["cat"]}</div>'
                f'</div></div>',
                unsafe_allow_html=True)

    with col_best:
        st.markdown(
            '<p style="color:#22c55e;font-weight:700;font-size:1rem;margin-bottom:.8rem;">'
            '🟢 Cleanest Cities</p>', unsafe_allow_html=True)
        for i, row in df.sort_values("aqi").reset_index(drop=True).iterrows():
            _, clr, emo = aqi_meta(row["aqi"])
            pct = min(100, row["aqi"] / 500 * 100)
            medal = "🥇" if i==0 else "🥈" if i==1 else "🥉" if i==2 else f"{i+1}"
            st.markdown(
                f'<div class="rank-card">'
                f'<div class="rank-num" style="background:{clr}33;color:{clr};">{medal}</div>'
                f'<div style="flex:1;">'
                f'<div style="display:flex;justify-content:space-between;margin-bottom:.3rem;">'
                f'<span style="color:white;font-weight:600;font-size:.9rem;">{row["city"]}</span>'
                f'<span style="color:{clr};font-weight:800;">{emo} {row["aqi"]}</span></div>'
                f'<div class="aqi-bar-bg">'
                f'<div style="width:{pct:.0f}%;background:{clr};height:8px;border-radius:4px;"></div></div>'
                f'<div style="color:rgba(255,255,255,.35);font-size:.7rem;margin-top:.2rem;">{row["cat"]}</div>'
                f'</div></div>',
                unsafe_allow_html=True)

# ── Tab 3: Map ────────────────────────────────────────────────────────────────
with tab3:
    st.markdown('<p class="section-title">🗺️ Geographic AQI Map</p>', unsafe_allow_html=True)

    map_df = df.dropna(subset=["lat","lon"])

    if not map_df.empty:
        fig_map = go.Figure()

        for _, row in map_df.iterrows():
            _, clr, emo = aqi_meta(row["aqi"])
            size = max(12, min(40, row["aqi"] / 10))
            fig_map.add_trace(go.Scattermapbox(
                lat=[row["lat"]], lon=[row["lon"]],
                mode="markers+text",
                marker=dict(size=size, color=clr, opacity=0.85),
                text=[f"{row['city']}"],
                textposition="top right",
                textfont=dict(color="white", size=10),
                hovertemplate=(
                    f"<b>{row['city']}</b><br>"
                    f"AQI: {row['aqi']} {emo}<br>"
                    f"Category: {row['cat']}<br>"
                    f"Station: {row['station']}<extra></extra>"
                ),
                showlegend=False,
            ))

        # Center map on India
        center_lat = map_df["lat"].mean()
        center_lon = map_df["lon"].mean()

        fig_map.update_layout(
            mapbox=dict(
                style="carto-darkmatter",
                center=dict(lat=center_lat, lon=center_lon),
                zoom=4.5,
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=0, b=0),
            height=520,
        )
        st.plotly_chart(fig_map, use_container_width=True)

        # Map legend
        legend_html = '<div style="display:flex;gap:1rem;flex-wrap:wrap;margin-top:.5rem;">'
        for cat, clr in [("Good","#22c55e"),("Satisfactory","#84cc16"),("Moderate","#eab308"),
                         ("Poor","#f97316"),("Very Poor","#ef4444"),("Severe","#7f1d1d")]:
            legend_html += (
                f'<div style="display:flex;align-items:center;gap:.4rem;">'
                f'<div style="width:12px;height:12px;border-radius:50%;background:{clr};"></div>'
                f'<span style="color:rgba(255,255,255,.6);font-size:.78rem;">{cat}</span>'
                f'</div>')
        legend_html += '</div>'
        st.markdown(legend_html, unsafe_allow_html=True)
    else:
        st.info("Map coordinates not available for selected cities. Try different cities.")

# ── Tab 4: Data Table ─────────────────────────────────────────────────────────
with tab4:
    st.markdown('<p class="section-title">📋 Detailed Data</p>', unsafe_allow_html=True)

    display_df = df[["city","aqi","cat","station"]].copy()
    display_df.columns = ["City","AQI","Category","Monitoring Station"]
    display_df = display_df.sort_values("AQI", ascending=False).reset_index(drop=True)
    display_df.index += 1

    st.dataframe(
        display_df,
        use_container_width=True,
        height=400,
    )

    st.markdown("<br>", unsafe_allow_html=True)
    csv_out = display_df.to_csv()
    st.download_button(
        "⬇️ Download Comparison CSV",
        csv_out,
        f"city_comparison_{now.strftime('%Y%m%d_%H%M')}.csv",
        "text/csv",
        use_container_width=False,
    )

    # Insights
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-title">💡 Key Insights</p>', unsafe_allow_html=True)

    insights = []
    if worst["aqi"] > 200:
        insights.append(f"🚨 **{worst['city']}** has the worst air quality (AQI {worst['aqi']}) — avoid outdoor activities")
    if best["aqi"] <= 100:
        insights.append(f"🌿 **{best['city']}** has the cleanest air (AQI {best['aqi']}) — safe for all activities")
    if above200 > 0:
        insights.append(f"⚠️ **{above200} out of {len(df)} cities** have Poor or worse air quality today")
    diff = worst["aqi"] - best["aqi"]
    if diff > 100:
        insights.append(f"📊 AQI difference between worst and best city is **{diff} points** — significant variation")
    if avg > 150:
        insights.append(f"📈 Average AQI of **{avg:.0f}** across selected cities indicates widespread moderate pollution")

    for ins in insights:
        st.markdown(
            f'<div style="background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);'
            f'border-radius:12px;padding:.8rem 1rem;margin-bottom:.4rem;">'
            f'<p style="color:rgba(255,255,255,.8);margin:0;font-size:.88rem;">{ins}</p>'
            f'</div>', unsafe_allow_html=True)
