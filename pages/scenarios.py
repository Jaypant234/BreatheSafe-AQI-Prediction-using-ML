"""
What-If Simulator — Advanced with live chart, presets, policy impact
"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np

def aqi_meta(aqi):
    if aqi <= 50:   return "Good",        "#22c55e","😊"
    if aqi <= 100:  return "Satisfactory","#84cc16","🙂"
    if aqi <= 200:  return "Moderate",    "#eab308","😐"
    if aqi <= 300:  return "Poor",        "#f97316","😷"
    if aqi <= 400:  return "Very Poor",   "#ef4444","🤢"
    return               "Severe",        "#7f1d1d","☠️"

def simulate(base, wind=0, rain=0, temp=0, humidity=0,
             traffic=0, green=0, industry=0, ev_adoption=0, wfh=0):
    aqi = float(base)
    changes = []
    if wind:
        d = -wind * 0.08 * base; aqi += d; changes.append(("🌬️ Wind", d))
    if rain:
        d = -min(0.6, rain*0.06)*base; aqi += d; changes.append(("🌧️ Rain", d))
    if temp:
        d = temp*0.02*base; aqi += d; changes.append(("🌡️ Temp", d))
    if humidity:
        d = humidity*0.003*base; aqi += d; changes.append(("💧 Humidity", d))
    if traffic:
        d = -(traffic/100)*0.30*base; aqi += d; changes.append(("🚗 Traffic", d))
    if green:
        d = -min(0.3, green*0.005)*base; aqi += d; changes.append(("🌳 Green", d))
    if industry:
        d = (industry/100)*0.25*base; aqi += d; changes.append(("🏭 Industry", d))
    if ev_adoption:
        d = -(ev_adoption/100)*0.15*base; aqi += d; changes.append(("⚡ EVs", d))
    if wfh:
        d = -(wfh/100)*0.12*base; aqi += d; changes.append(("🏠 WFH", d))
    return max(5, round(aqi, 1)), changes

PRESETS = {
    "🌧️ Monsoon":       dict(rain=15, wind=2, humidity=30),
    "🔒 Lockdown":      dict(traffic=80, industry=-60, wfh=80),
    "🌳 Green City":    dict(green=40, traffic=30, ev_adoption=50),
    "🏭 Industrial":    dict(industry=50, wind=-1),
    "❄️ Winter Smog":   dict(wind=-1.5, temp=-5, humidity=15),
    "☀️ Best Case":     dict(wind=3, traffic=50, rain=10, green=20, ev_adoption=40, wfh=30),
    "⚡ EV Revolution": dict(ev_adoption=80, traffic=20),
    "🏠 WFH Policy":    dict(wfh=60, traffic=40),
}

# ── Page ──────────────────────────────────────────────────────────────────────
base_aqi = st.session_state.get("calculated_aqi") or 150
place    = st.session_state.get("display_place", "—")
cat, color, emo = aqi_meta(base_aqi)

st.markdown(
    f'<div style="margin-bottom:1.5rem;">'
    f'<h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">What-If Simulator</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'Explore how changes affect air quality • 📍 {place}</p></div>',
    unsafe_allow_html=True)

# Current AQI banner
st.markdown(
    f'<div style="background:{color}18;border:1px solid {color}44;border-radius:16px;'
    f'padding:1rem 1.5rem;display:flex;align-items:center;gap:1.5rem;margin-bottom:1.5rem;">'
    f'<div style="font-size:2.5rem;">{emo}</div>'
    f'<div><div style="font-size:.75rem;color:rgba(255,255,255,.4);">Baseline AQI — {place}</div>'
    f'<div style="font-size:2.5rem;font-weight:900;color:{color};line-height:1;">{base_aqi}</div>'
    f'<div style="font-size:.85rem;color:{color};">{cat}</div></div>'
    f'<div style="margin-left:auto;color:rgba(255,255,255,.4);font-size:.82rem;">'
    f'Adjust sliders to simulate changes</div></div>',
    unsafe_allow_html=True)

tab_custom, tab_preset, tab_policy = st.tabs(["🎛️ Custom", "📋 Presets", "📜 Policy Impact"])

with tab_custom:
    col_l, col_r = st.columns(2)
    with col_l:
        st.markdown('<p style="color:rgba(255,255,255,.65);font-weight:600;margin-bottom:.6rem;">🌍 Weather Factors</p>', unsafe_allow_html=True)
        wind     = st.slider("🌬️ Wind Speed Change (m/s)",    -3.0, 5.0, 0.0, 0.5)
        rain     = st.slider("🌧️ Rainfall (mm)",               0.0, 20.0, 0.0, 1.0)
        temp     = st.slider("🌡️ Temperature Change (°C)",    -10.0, 10.0, 0.0, 1.0)
        humidity = st.slider("💧 Humidity Change (%)",        -30, 30, 0, 5)
    with col_r:
        st.markdown('<p style="color:rgba(255,255,255,.65);font-weight:600;margin-bottom:.6rem;">🏙️ Human Factors</p>', unsafe_allow_html=True)
        traffic    = st.slider("🚗 Traffic Reduction (%)",       0, 100, 0, 10)
        green      = st.slider("🌳 Green Cover Increase (%)",    0, 50, 0, 5)
        industry   = st.slider("🏭 Industrial Emissions (%)",   -100, 50, 0, 10)
        ev_adoption= st.slider("⚡ EV Adoption (%)",             0, 100, 0, 10)
        wfh        = st.slider("🏠 Work-From-Home (%)",          0, 100, 0, 10)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚀 Run Simulation", use_container_width=True):
        new_aqi, changes = simulate(base_aqi, wind=wind, rain=rain, temp=temp,
                                    humidity=humidity, traffic=traffic, green=green,
                                    industry=industry, ev_adoption=ev_adoption, wfh=wfh)
        st.session_state["sim_result"] = (new_aqi, changes)

    result = st.session_state.get("sim_result")
    if result:
        new_aqi, changes = result
        new_cat, new_color, new_emo = aqi_meta(new_aqi)
        delta = new_aqi - base_aqi
        delta_color = "#22c55e" if delta < 0 else "#ef4444"

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f'<div class="metric-tile"><div style="font-size:1.5rem;">{emo}</div>'
                f'<div class="val" style="color:{color};">{base_aqi}</div>'
                f'<div class="lbl">Original AQI</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(
                f'<div class="metric-tile"><div style="font-size:1.5rem;">{"📉" if delta<0 else "📈"}</div>'
                f'<div class="val" style="color:{delta_color};">{delta:+.1f}</div>'
                f'<div class="lbl">{"Improvement ✅" if delta<0 else "Worsening ⚠️"}</div></div>',
                unsafe_allow_html=True)
        with c3:
            st.markdown(
                f'<div class="metric-tile"><div style="font-size:1.5rem;">{new_emo}</div>'
                f'<div class="val" style="color:{new_color};">{new_aqi}</div>'
                f'<div class="lbl">New AQI — {new_cat}</div></div>', unsafe_allow_html=True)

        if changes:
            st.markdown("<br>", unsafe_allow_html=True)
            labels = [c[0] for c in changes]
            values = [c[1] for c in changes]
            fig = go.Figure(go.Waterfall(
                orientation="v",
                measure=["relative"]*len(changes)+["total"],
                x=labels+["Final AQI"],
                y=values+[new_aqi-base_aqi],
                base=base_aqi,
                connector={"line":{"color":"rgba(255,255,255,.15)"}},
                increasing={"marker":{"color":"#ef4444"}},
                decreasing={"marker":{"color":"#22c55e"}},
                totals={"marker":{"color":new_color}},
                text=[f"{v:+.1f}" for v in values]+[f"{new_aqi:.0f}"],
                textfont={"color":"white","size":11},
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="rgba(255,255,255,.65)", height=350,
                margin=dict(l=0,r=0,t=20,b=0),
                xaxis=dict(gridcolor="rgba(255,255,255,.04)"),
                yaxis=dict(gridcolor="rgba(255,255,255,.04)", title="AQI"),
                title=dict(text="AQI Change Breakdown", font=dict(color="white",size=13)),
            )
            st.plotly_chart(fig, use_container_width=True)

with tab_preset:
    st.markdown('<p style="color:rgba(255,255,255,.5);font-size:.88rem;margin-bottom:1rem;">Click any scenario to instantly simulate its impact</p>', unsafe_allow_html=True)
    cols = st.columns(4)
    for i, (name, params) in enumerate(PRESETS.items()):
        with cols[i % 4]:
            new_aqi, _ = simulate(base_aqi, **params)
            new_cat, new_color, new_emo = aqi_meta(new_aqi)
            delta = new_aqi - base_aqi
            delta_color = "#22c55e" if delta < 0 else "#ef4444"
            if st.button(name, key=f"preset_{i}", use_container_width=True):
                st.session_state["sim_result"] = simulate(base_aqi, **params)
                st.rerun()
            st.markdown(
                f'<div style="background:{new_color}18;border:1px solid {new_color}33;'
                f'border-radius:12px;padding:.7rem;text-align:center;margin-bottom:.5rem;">'
                f'<div style="font-size:1.5rem;">{new_emo}</div>'
                f'<div style="font-size:1.4rem;font-weight:800;color:{new_color};">{new_aqi}</div>'
                f'<div style="color:{delta_color};font-size:.8rem;font-weight:600;">{delta:+.1f}</div>'
                f'</div>', unsafe_allow_html=True)

with tab_policy:
    st.markdown('<p style="color:rgba(255,255,255,.6);font-size:.88rem;margin-bottom:1rem;">See how government policies could improve air quality</p>', unsafe_allow_html=True)

    policies = [
        ("🚌 Public Transport Expansion", dict(traffic=30, ev_adoption=20), "Reduce private vehicles by 30%"),
        ("🌳 Urban Greening Program",      dict(green=25, traffic=10),       "Plant 1M trees, green corridors"),
        ("⚡ EV Mandate by 2030",          dict(ev_adoption=60, traffic=15), "All new vehicles electric"),
        ("🏭 Industrial Emission Norms",   dict(industry=-40),               "Stricter emission standards"),
        ("🏠 Hybrid Work Policy",          dict(wfh=40, traffic=25),         "3 days WFH for IT sector"),
        ("🌾 Stubble Burning Ban",         dict(industry=-20, wind=1),       "Alternative crop management"),
    ]

    pol_html = '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:.7rem;">'
    for name, params, desc in policies:
        new_aqi, _ = simulate(base_aqi, **params)
        delta = new_aqi - base_aqi
        new_cat, new_color, _ = aqi_meta(new_aqi)
        delta_color = "#22c55e" if delta < 0 else "#ef4444"
        pct = abs(delta) / base_aqi * 100
        pol_html += (
            f'<div style="background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);'
            f'border-radius:14px;padding:1rem;">'
            f'<div style="font-weight:700;color:white;font-size:.9rem;margin-bottom:.3rem;">{name}</div>'
            f'<div style="color:rgba(255,255,255,.45);font-size:.76rem;margin-bottom:.6rem;">{desc}</div>'
            f'<div style="display:flex;justify-content:space-between;align-items:center;">'
            f'<span style="color:{new_color};font-weight:700;">AQI → {new_aqi}</span>'
            f'<span style="color:{delta_color};font-weight:600;">{delta:+.1f} ({pct:.0f}%)</span>'
            f'</div>'
            f'<div style="background:rgba(255,255,255,.08);border-radius:4px;height:5px;margin-top:.5rem;">'
            f'<div style="width:{min(100,pct):.0f}%;background:{delta_color};height:5px;border-radius:4px;"></div>'
            f'</div></div>')
    pol_html += "</div>"
    st.markdown(pol_html, unsafe_allow_html=True)
