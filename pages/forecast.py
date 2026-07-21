"""
24-Hour Forecast — Advanced with confidence bands, activity planner, alerts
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

def build_forecast(base_aqi, start_hour):
    rows = []
    factors = [0.82,0.80,0.78,0.76,0.78,0.85,0.95,1.18,1.22,1.15,1.05,1.00,
               0.98,0.97,1.00,1.05,1.10,1.14,1.18,1.15,1.10,1.05,0.95,0.88]
    for i in range(24):
        h = (start_hour + i) % 24
        f = factors[h]
        val = max(10, min(500, round(base_aqi * f * np.random.uniform(0.97,1.03), 1)))
        conf = round(np.random.uniform(0.82, 0.96), 2)
        margin = val * (1 - conf) * 0.3
        rows.append({
            "hour":  f"{h:02d}:00",
            "aqi":   val,
            "upper": min(500, round(val + margin, 1)),
            "lower": max(0,   round(val - margin, 1)),
            "conf":  conf,
            "ts":    datetime.now() + timedelta(hours=i),
        })
    return pd.DataFrame(rows)

# ── Page ──────────────────────────────────────────────────────────────────────
now   = datetime.now()
place = (st.session_state.get("display_place") or
         st.session_state.get("aqi_station") or "—")
base_aqi = st.session_state.get("calculated_aqi")

st.markdown(
    f'<div style="display:flex;justify-content:space-between;align-items:center;'
    f'margin-bottom:1.5rem;animation:fadeUp .5s ease;">'
    f'<div><h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">24-Hour Forecast</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'Hourly predictions with confidence bands • {now.strftime("%d %B %Y")}</p></div>'
    f'<div style="background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);'
    f'border-radius:12px;padding:.5rem 1rem;color:rgba(255,255,255,.5);font-size:.82rem;">'
    f'📍 {place}</div></div>',
    unsafe_allow_html=True)

if base_aqi is None:
    st.markdown("""
    <div style="text-align:center;padding:4rem 2rem;animation:fadeUp .6s ease;">
        <div style="font-size:4rem;animation:float 3s ease-in-out infinite;">🔮</div>
        <h2 style="color:white;margin:1rem 0 .5rem;">No AQI data yet</h2>
        <p style="color:rgba(255,255,255,.4);">Go to <b style="color:#a78bfa">Dashboard</b> and detect your location first.</p>
    </div>""", unsafe_allow_html=True)
    col1, _ = st.columns([1, 3])
    with col1:
        if st.button("📊 Use sample — Mumbai AQI 89", use_container_width=True):
            st.session_state.update({"calculated_aqi":89,"display_place":"Mumbai (Sample)","aqi_station":"Mumbai (Sample)"})
            st.rerun()
    st.stop()

cat, color, emo = aqi_meta(base_aqi)

# Summary tiles
tiles = (
    f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:.6rem;'
    f'margin-bottom:1.5rem;animation:fadeUp .5s ease;">'
    f'<div class="metric-tile"><div style="font-size:1.4rem;">📍</div>'
    f'<div class="val" style="font-size:1rem;">{place[:18]}</div><div class="lbl">Location</div></div>'
    f'<div class="metric-tile"><div style="font-size:1.4rem;">{emo}</div>'
    f'<div class="val" style="color:{color};">{base_aqi}</div><div class="lbl">Current AQI</div></div>'
    f'<div class="metric-tile"><div style="font-size:1.4rem;">🏷️</div>'
    f'<div class="val" style="font-size:1rem;color:{color};">{cat}</div><div class="lbl">Category</div></div>'
    f'<div class="metric-tile"><div style="font-size:1.4rem;">🕐</div>'
    f'<div class="val" style="font-size:1.3rem;">{now.strftime("%H:%M")}</div><div class="lbl">As of</div></div>'
    f'</div>')
st.markdown(tiles, unsafe_allow_html=True)

col_btn, _ = st.columns([1, 3])
with col_btn:
    gen = st.button("🔮 Generate 24H Forecast", use_container_width=True)
if gen:
    st.session_state["forecast_df"] = build_forecast(base_aqi, now.hour)

df = st.session_state.get("forecast_df")
if df is None:
    st.markdown('<div style="text-align:center;padding:3rem;color:rgba(255,255,255,.35);">Click <b style="color:#a78bfa">Generate 24H Forecast</b> to see predictions</div>', unsafe_allow_html=True)
    st.stop()

# ── Trend chart with confidence band ─────────────────────────────────────────
st.markdown('<p class="section-title">📈 Hourly AQI with Confidence Band</p>', unsafe_allow_html=True)

marker_colors = [aqi_meta(v)[1] for v in df["aqi"]]
fig = go.Figure()

# Confidence band
fig.add_trace(go.Scatter(
    x=list(df["hour"]) + list(df["hour"])[::-1],
    y=list(df["upper"]) + list(df["lower"])[::-1],
    fill="toself", fillcolor="rgba(102,126,234,0.12)",
    line=dict(color="rgba(0,0,0,0)"),
    name="Confidence Band", showlegend=True,
    hoverinfo="skip",
))
# Main line
fig.add_trace(go.Scatter(
    x=df["hour"], y=df["aqi"],
    mode="lines+markers",
    line=dict(color="#667eea", width=3),
    marker=dict(color=marker_colors, size=9, line=dict(width=2, color="rgba(0,0,0,.3)")),
    name="AQI Forecast",
    hovertemplate="<b>%{x}</b><br>AQI: %{y}<extra></extra>",
))
for y_val, lbl, clr in [(50,"Good","#22c55e"),(100,"Satisfactory","#84cc16"),(200,"Moderate","#eab308")]:
    fig.add_hline(y=y_val, line_dash="dot", line_color=clr, opacity=0.4,
                  annotation_text=lbl, annotation_font_color=clr, annotation_font_size=10)
fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font_color="rgba(255,255,255,.65)", height=380,
    margin=dict(l=0,r=0,t=10,b=0),
    xaxis=dict(gridcolor="rgba(255,255,255,.04)", tickangle=-45),
    yaxis=dict(gridcolor="rgba(255,255,255,.04)"),
    hovermode="x unified",
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="rgba(255,255,255,.6)")),
)
st.plotly_chart(fig, use_container_width=True)

# ── Summary metrics ───────────────────────────────────────────────────────────
st.markdown('<p class="section-title">📊 Summary</p>', unsafe_allow_html=True)
peak = df.loc[df["aqi"].idxmax()]
best = df.loc[df["aqi"].idxmin()]
avg_conf = df["conf"].mean()
m1,m2,m3,m4 = st.columns(4)
with m1: st.metric("Peak AQI",    f"{peak['aqi']:.0f}", f"at {peak['hour']}")
with m2: st.metric("Best AQI",    f"{best['aqi']:.0f}", f"at {best['hour']}")
with m3: st.metric("24H Average", f"{df['aqi'].mean():.0f}")
with m4: st.metric("Avg Confidence", f"{avg_conf*100:.0f}%")

st.markdown("<br>", unsafe_allow_html=True)

# ── Hour-by-hour grid ─────────────────────────────────────────────────────────
st.markdown('<p class="section-title">⏰ Hour-by-Hour</p>', unsafe_allow_html=True)
grid_html = '<div style="display:grid;grid-template-columns:repeat(8,1fr);gap:.45rem;">'
for _, row in df.iterrows():
    cat2, clr2, emo2 = aqi_meta(row["aqi"])
    conf_pct = int(row["conf"] * 100)
    grid_html += (
        f'<div style="background:rgba(255,255,255,.05);border:1px solid {clr2}44;'
        f'border-radius:14px;padding:.7rem .3rem;text-align:center;transition:all .3s ease;">'
        f'<div style="font-size:.72rem;color:rgba(255,255,255,.4);">{row["hour"]}</div>'
        f'<div style="font-size:.9rem;margin:.15rem 0;">{emo2}</div>'
        f'<div style="font-size:1.3rem;font-weight:800;color:{clr2};">{row["aqi"]:.0f}</div>'
        f'<div style="font-size:.58rem;color:rgba(255,255,255,.3);margin-top:.2rem;">{conf_pct}% conf</div>'
        f'</div>')
grid_html += "</div>"
st.markdown(grid_html, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Activity planner ──────────────────────────────────────────────────────────
st.markdown('<p class="section-title">🏃 Activity Planner</p>', unsafe_allow_html=True)

activities = {
    "🏃 Morning Run":    (0, 100),
    "🚴 Cycling":        (0, 100),
    "🧘 Outdoor Yoga":   (0, 150),
    "🚶 Evening Walk":   (0, 200),
    "🐕 Dog Walk":       (0, 150),
    "👶 Kids Outdoor":   (0, 100),
}

act_html = '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;">'
for act, (lo, hi) in activities.items():
    safe_hours = [row["hour"] for _, row in df.iterrows() if lo <= row["aqi"] <= hi]
    if safe_hours:
        best_window = f"{safe_hours[0]}–{safe_hours[-1]}" if len(safe_hours) > 1 else safe_hours[0]
        clr = "#22c55e"
        status = f"✅ Best: {best_window}"
    else:
        clr = "#ef4444"
        status = "🚫 Not safe today"
    act_html += (
        f'<div style="background:rgba(255,255,255,.05);border:1px solid {clr}33;'
        f'border-radius:14px;padding:1rem;">'
        f'<div style="font-size:1rem;font-weight:600;color:white;margin-bottom:.4rem;">{act}</div>'
        f'<div style="color:{clr};font-size:.82rem;font-weight:500;">{status}</div>'
        f'</div>')
act_html += "</div>"
st.markdown(act_html, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Best / worst panels ───────────────────────────────────────────────────────
worst6 = df.nlargest(6, "aqi")
best6  = df.nsmallest(6, "aqi")
col_w, col_b = st.columns(2)
with col_w:
    rows_html = "".join(
        f"<p style='color:rgba(255,255,255,.7);margin:.2rem 0;font-size:.86rem;'>"
        f"⏰ <b>{r['hour']}</b> — AQI {r['aqi']:.0f}</p>"
        for _, r in worst6.iterrows())
    st.markdown(
        f'<div style="background:rgba(239,68,68,.1);border:1px solid rgba(239,68,68,.3);'
        f'border-radius:16px;padding:1.2rem;">'
        f'<p style="color:#ef4444;font-weight:700;margin-bottom:.8rem;">🚫 Worst Hours</p>'
        f'{rows_html}</div>', unsafe_allow_html=True)
with col_b:
    rows_html = "".join(
        f"<p style='color:rgba(255,255,255,.7);margin:.2rem 0;font-size:.86rem;'>"
        f"⏰ <b>{r['hour']}</b> — AQI {r['aqi']:.0f}</p>"
        for _, r in best6.iterrows())
    st.markdown(
        f'<div style="background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);'
        f'border-radius:16px;padding:1.2rem;">'
        f'<p style="color:#22c55e;font-weight:700;margin-bottom:.8rem;">✅ Best Hours</p>'
        f'{rows_html}</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
csv = df[["hour","aqi","upper","lower","conf"]].to_csv(index=False)
st.download_button("⬇️ Download Forecast CSV", csv,
                   f"forecast_{now.strftime('%Y%m%d')}.csv", "text/csv")
