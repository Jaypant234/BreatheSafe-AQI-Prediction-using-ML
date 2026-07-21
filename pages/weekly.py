"""
Weekly Outlook — Advanced 7-day with trend analysis, seasonal context, export
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

def aqi_meta(aqi):
    if aqi <= 50:   return "Good",        "#22c55e","😊"
    if aqi <= 100:  return "Satisfactory","#84cc16","🙂"
    if aqi <= 200:  return "Moderate",    "#eab308","😐"
    if aqi <= 300:  return "Poor",        "#f97316","😷"
    if aqi <= 400:  return "Very Poor",   "#ef4444","🤢"
    return               "Severe",        "#7f1d1d","☠️"

def build_weekly(base_aqi):
    rows = []
    day_factors = [1.02, 1.00, 0.98, 0.99, 1.03, 1.05, 1.04]
    for i in range(7):
        d = datetime.now() + timedelta(days=i)
        is_we = d.weekday() >= 5
        aqi = max(20, min(500, round(
            base_aqi * day_factors[i] * (1.03 if is_we else 0.98)
            * np.random.uniform(0.97, 1.03), 1)))
        month = d.month
        season = ("Winter" if month in [12,1,2] else "Summer" if month in [3,4,5]
                  else "Monsoon" if month in [6,7,8,9] else "Post-Monsoon")
        rows.append({
            "day": d.strftime("%A"), "short": d.strftime("%a"),
            "date": d.strftime("%d %b"), "aqi": aqi,
            "weekend": is_we, "season": season,
            "min_aqi": max(10, round(aqi * 0.82, 0)),
            "max_aqi": min(500, round(aqi * 1.18, 0)),
        })
    return pd.DataFrame(rows)

# ── Page ──────────────────────────────────────────────────────────────────────
place    = st.session_state.get("display_place", "—")
base_aqi = st.session_state.get("calculated_aqi")

st.markdown(
    f'<div style="margin-bottom:1.5rem;">'
    f'<h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">Weekly Outlook</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'7-day air quality forecast • 📍 {place}</p></div>',
    unsafe_allow_html=True)

if base_aqi is None:
    st.info("ℹ️ Go to **Dashboard**, detect your location, then come back here.")
    col1, _ = st.columns([1, 3])
    with col1:
        if st.button("Use sample — Mumbai AQI 89", use_container_width=True):
            st.session_state.update({"calculated_aqi":89,"display_place":"Mumbai (Sample)"})
            st.rerun()
    st.stop()

col_btn, _ = st.columns([1, 3])
with col_btn:
    gen = st.button("📅 Generate Weekly Forecast", use_container_width=True)
if gen:
    st.session_state["weekly_df"] = build_weekly(base_aqi)

df = st.session_state.get("weekly_df")
if df is None:
    st.markdown('<div style="text-align:center;padding:3rem;color:rgba(255,255,255,.35);">Click <b style="color:#a78bfa">Generate Weekly Forecast</b></div>', unsafe_allow_html=True)
    st.stop()

# ── Chart with range band ─────────────────────────────────────────────────────
st.markdown('<p class="section-title">📈 7-Day Trend with Range</p>', unsafe_allow_html=True)

x_labels = df["short"] + " " + df["date"]
colors = [aqi_meta(v)[1] for v in df["aqi"]]

fig = go.Figure()
# Range band
fig.add_trace(go.Scatter(
    x=list(x_labels) + list(x_labels)[::-1],
    y=list(df["max_aqi"]) + list(df["min_aqi"])[::-1],
    fill="toself", fillcolor="rgba(102,126,234,0.1)",
    line=dict(color="rgba(0,0,0,0)"),
    name="Daily Range", showlegend=True, hoverinfo="skip",
))
# Bars
fig.add_trace(go.Bar(
    x=x_labels, y=df["aqi"],
    marker_color=colors,
    text=df["aqi"].astype(int),
    textposition="outside",
    textfont=dict(color="white", size=12),
    name="AQI",
    hovertemplate="<b>%{x}</b><br>AQI: %{y}<extra></extra>",
))
fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font_color="rgba(255,255,255,.65)", height=340,
    margin=dict(l=0,r=0,t=30,b=0),
    xaxis=dict(gridcolor="rgba(255,255,255,.04)"),
    yaxis=dict(gridcolor="rgba(255,255,255,.04)"),
    bargap=0.35,
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="rgba(255,255,255,.6)")),
)
st.plotly_chart(fig, use_container_width=True)

# ── Day cards ─────────────────────────────────────────────────────────────────
st.markdown('<p class="section-title">📋 Day-by-Day</p>', unsafe_allow_html=True)

cards_html = '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:.55rem;">'
for _, row in df.iterrows():
    cat, clr, emo = aqi_meta(row["aqi"])
    we_badge = ('<div style="font-size:.58rem;color:#fbbf24;margin-bottom:.2rem;">🏖 Weekend</div>'
                if row["weekend"] else '<div style="height:.9rem;"></div>')
    cards_html += (
        f'<div style="background:rgba(255,255,255,.05);border:1px solid {clr}55;'
        f'border-radius:16px;padding:.9rem .4rem;text-align:center;transition:all .3s ease;">'
        f'{we_badge}'
        f'<div style="font-size:.88rem;font-weight:700;color:white;">{row["short"]}</div>'
        f'<div style="font-size:.7rem;color:rgba(255,255,255,.4);">{row["date"]}</div>'
        f'<div style="font-size:1.8rem;margin:.3rem 0;">{emo}</div>'
        f'<div style="font-size:1.5rem;font-weight:800;color:{clr};">{int(row["aqi"])}</div>'
        f'<div style="font-size:.6rem;color:{clr};margin-top:.15rem;">{cat}</div>'
        f'<div style="font-size:.58rem;color:rgba(255,255,255,.25);margin-top:.2rem;">'
        f'{int(row["min_aqi"])}–{int(row["max_aqi"])}</div>'
        f'</div>')
cards_html += "</div>"
st.markdown(cards_html, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Summary metrics ───────────────────────────────────────────────────────────
best  = df.loc[df["aqi"].idxmin()]
worst = df.loc[df["aqi"].idxmax()]
we_avg = df[df["weekend"]]["aqi"].mean() if df["weekend"].any() else 0
wd_avg = df[~df["weekend"]]["aqi"].mean()

m1,m2,m3,m4 = st.columns(4)
with m1: st.metric("Best Day",    best["day"],  f"AQI {best['aqi']:.0f}")
with m2: st.metric("Worst Day",   worst["day"], f"AQI {worst['aqi']:.0f}")
with m3: st.metric("Weekday Avg", f"{wd_avg:.0f}")
with m4: st.metric("Weekend Avg", f"{we_avg:.0f}" if we_avg else "N/A")

st.markdown("<br>", unsafe_allow_html=True)

# ── Seasonal context ──────────────────────────────────────────────────────────
season = df.iloc[0]["season"]
season_info = {
    "Winter":      ("❄️", "Winter pollution is typically higher due to temperature inversions and crop burning."),
    "Summer":      ("☀️", "Summer heat can increase ozone levels. Dust storms may spike PM10."),
    "Monsoon":     ("🌧️", "Monsoon rains wash out pollutants. Expect the cleanest air of the year."),
    "Post-Monsoon":("🍂", "Post-monsoon sees rising pollution as temperatures drop and winds slow."),
}
s_icon, s_msg = season_info.get(season, ("🌍", "Seasonal patterns affect air quality."))
st.markdown(
    f'<div style="background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);'
    f'border-radius:14px;padding:1rem 1.2rem;display:flex;gap:.8rem;align-items:flex-start;">'
    f'<span style="font-size:1.8rem;">{s_icon}</span>'
    f'<div><div style="color:white;font-weight:600;margin-bottom:.2rem;">{season} Season Context</div>'
    f'<div style="color:rgba(255,255,255,.55);font-size:.85rem;">{s_msg}</div></div>'
    f'</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

col_g, col_b = st.columns(2)
with col_g:
    st.success(f"✅ **Best day:** {best['day']} ({best['date']}) — AQI {best['aqi']:.0f}")
with col_b:
    st.error(f"🚫 **Worst day:** {worst['day']} ({worst['date']}) — AQI {worst['aqi']:.0f}")

st.markdown("<br>", unsafe_allow_html=True)
csv = df[["day","date","aqi","min_aqi","max_aqi","season"]].to_csv(index=False)
st.download_button("⬇️ Download Weekly CSV", csv,
                   f"weekly_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv")
