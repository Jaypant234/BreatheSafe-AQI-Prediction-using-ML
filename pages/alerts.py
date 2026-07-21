"""
Smart Alerts & Insights Page
- Anomaly detection with spike visualization
- SAFAR data integration
- Threshold alerts
- Morning digest
- Bad-air-day predictions
- Nearest station info
"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.anomaly import (
    detect_anomalies, generate_aqi_history, fetch_safar,
    check_threshold_alerts, predict_bad_air_day, morning_digest,
    AQI_THRESHOLDS,
)

def aqi_meta(aqi):
    if aqi <= 50:   return "Good",        "#22c55e","😊"
    if aqi <= 100:  return "Satisfactory","#84cc16","🙂"
    if aqi <= 200:  return "Moderate",    "#eab308","😐"
    if aqi <= 300:  return "Poor",        "#f97316","😷"
    if aqi <= 400:  return "Very Poor",   "#ef4444","🤢"
    return               "Severe",        "#7f1d1d","☠️"

# ── Page ──────────────────────────────────────────────────────────────────────
aqi   = st.session_state.get("calculated_aqi") or 150
place = st.session_state.get("display_place", "—")
cat, color, emo = aqi_meta(aqi)

st.markdown(
    f'<div style="margin-bottom:1.5rem;">'
    f'<h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">🔔 Smart Alerts & Insights</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'Anomaly detection, SAFAR data, threshold alerts • 📍 {place}</p></div>',
    unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔔 Alerts", "📊 Anomaly Detection", "🌐 SAFAR Data",
    "🌅 Morning Digest", "📍 Station Info"
])

# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown('<p class="section-title">🔔 Threshold Alerts</p>', unsafe_allow_html=True)

    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.markdown('<p style="color:rgba(255,255,255,.65);font-size:.88rem;margin-bottom:.5rem;">Set your alert threshold</p>', unsafe_allow_html=True)
        user_threshold = st.select_slider(
            "Alert me when AQI exceeds",
            options=[50, 100, 150, 200, 250, 300, 400],
            value=st.session_state.get("alert_threshold", 150),
            label_visibility="collapsed",
        )
        st.session_state["alert_threshold"] = user_threshold
        _, thr_color, _ = aqi_meta(user_threshold)
        st.markdown(
            f'<div style="background:{thr_color}18;border:1px solid {thr_color}44;'
            f'border-radius:12px;padding:.8rem;text-align:center;margin-top:.5rem;">'
            f'<div style="color:{thr_color};font-weight:700;font-size:1.1rem;">Alert at AQI {user_threshold}</div>'
            f'<div style="color:rgba(255,255,255,.4);font-size:.75rem;margin-top:.2rem;">'
            f'{"🔴 Currently exceeded!" if aqi > user_threshold else "✅ Currently safe"}</div>'
            f'</div>', unsafe_allow_html=True)

    with col_b:
        alerts = check_threshold_alerts(aqi, user_threshold, place)

        # Always show current status
        if aqi > user_threshold:
            st.error(f"🚨 **ALERT ACTIVE** — AQI {aqi:.0f} exceeds your threshold of {user_threshold}")
        else:
            st.success(f"✅ **All Clear** — AQI {aqi:.0f} is below your threshold of {user_threshold}")

        # Predicted bad days
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p style="color:rgba(255,255,255,.65);font-size:.88rem;margin-bottom:.5rem;">📅 Predicted Bad Air Days (next 7 days)</p>', unsafe_allow_html=True)

        import numpy as np
        from datetime import datetime, timedelta
        factors = [1.02,1.00,0.98,0.99,1.03,1.05,1.04]
        weekly_forecast = [max(20, min(500, round(aqi * f * np.random.uniform(0.97,1.03), 0)))
                           for f in factors]
        bad_days = predict_bad_air_day(weekly_forecast, threshold=user_threshold)

        if bad_days:
            for bd in bad_days:
                _, bd_color, _ = aqi_meta(bd["aqi"])
                days_txt = "Tomorrow" if bd["days_away"] == 1 else f"In {bd['days_away']} days"
                st.markdown(
                    f'<div style="background:{bd_color}18;border:1px solid {bd_color}44;'
                    f'border-radius:12px;padding:.7rem 1rem;margin-bottom:.4rem;'
                    f'display:flex;justify-content:space-between;align-items:center;">'
                    f'<div><span style="color:white;font-weight:600;">{bd["day"]}</span>'
                    f'<span style="color:rgba(255,255,255,.4);font-size:.8rem;margin-left:.5rem;">{bd["date"]}</span></div>'
                    f'<div style="display:flex;align-items:center;gap:.8rem;">'
                    f'<span style="color:{bd_color};font-weight:700;">AQI {bd["aqi"]:.0f}</span>'
                    f'<span style="color:rgba(255,255,255,.4);font-size:.78rem;">{days_txt}</span>'
                    f'</div></div>', unsafe_allow_html=True)
        else:
            st.success(f"✅ No days predicted to exceed AQI {user_threshold} this week!")

    # Alert types info
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-title">📋 Alert Types</p>', unsafe_allow_html=True)
    alert_types = [
        ("🚨", "Threshold Alert",    "Triggers when AQI crosses your set limit",          aqi > user_threshold),
        ("📈", "Spike Warning",      "Sudden 50%+ increase detected in last 3 hours",     False),
        ("🌅", "Morning Digest",     "Daily 7 AM summary of today's air quality",         True),
        ("📍", "Zone Entry Alert",   "Alert when entering high-pollution area",            False),
        ("📉", "Clean Air Alert",    "Notify when AQI drops below 50 (Good)",             aqi <= 50),
        ("🔮", "Forecast Warning",   "Alert 24h before predicted bad air day",            len(bad_days) > 0),
    ]
    al_html = '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;">'
    for icon, title, desc, active in alert_types:
        clr = "#22c55e" if active else "rgba(255,255,255,.2)"
        status = "ACTIVE" if active else "INACTIVE"
        al_html += (
            f'<div style="background:rgba(255,255,255,.05);border:1px solid {clr}44;'
            f'border-radius:14px;padding:1rem;">'
            f'<div style="display:flex;justify-content:space-between;align-items:flex-start;">'
            f'<span style="font-size:1.5rem;">{icon}</span>'
            f'<span style="font-size:.65rem;font-weight:700;color:{clr};'
            f'background:{clr}22;padding:.15rem .5rem;border-radius:50px;">{status}</span></div>'
            f'<div style="color:white;font-weight:600;font-size:.88rem;margin:.4rem 0 .2rem;">{title}</div>'
            f'<div style="color:rgba(255,255,255,.4);font-size:.76rem;">{desc}</div>'
            f'</div>')
    al_html += "</div>"
    st.markdown(al_html, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<p class="section-title">📊 Anomaly Detection — Last 48 Hours</p>', unsafe_allow_html=True)

    # How it works — always visible at top
    st.markdown("""
    <div style="background:rgba(102,126,234,.15);border:1px solid rgba(102,126,234,.3);
                border-radius:14px;padding:1rem 1.2rem;margin-bottom:1rem;">
        <p style="color:#a78bfa;font-weight:700;margin-bottom:.5rem;">🔬 How Anomaly Detection Works</p>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.8rem;">
            <div style="color:rgba(255,255,255,.75);font-size:.82rem;">
                <b style="color:white;">Step 1 — Rolling Window</b><br>
                For each hour, we look at the previous 6 hours as the baseline
            </div>
            <div style="color:rgba(255,255,255,.75);font-size:.82rem;">
                <b style="color:white;">Step 2 — Z-Score</b><br>
                If current value deviates &gt;2σ from baseline mean, it's flagged
            </div>
            <div style="color:rgba(255,255,255,.75);font-size:.82rem;">
                <b style="color:white;">Step 3 — Severity</b><br>
                Z&gt;2.0 = Moderate 🟡 &nbsp; Z&gt;2.5 = High 🟠 &nbsp; Z&gt;3.5 = Critical 🔴
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    history = generate_aqi_history(aqi, hours=48)
    anomalies = detect_anomalies(history, window=6, z_threshold=2.0)

    from datetime import datetime as _dt, timedelta as _td
    _now = _dt.now()
    timestamps = [(_now - _td(hours=47-i)).strftime("%d/%m %H:00") for i in range(48)]

    fig_a = go.Figure()
    # Shaded normal range
    baseline_vals = []
    for i in range(6, len(history)):
        baseline_vals.append(np.mean(history[i-6:i]))
    baseline_vals = [baseline_vals[0]]*6 + baseline_vals
    std_vals = []
    for i in range(6, len(history)):
        std_vals.append(np.std(history[i-6:i]))
    std_vals = [std_vals[0]]*6 + std_vals

    upper_band = [min(500, b + 2*s) for b,s in zip(baseline_vals, std_vals)]
    lower_band = [max(0,   b - 2*s) for b,s in zip(baseline_vals, std_vals)]

    # Normal range band
    fig_a.add_trace(go.Scatter(
        x=timestamps + timestamps[::-1],
        y=upper_band + lower_band[::-1],
        fill="toself", fillcolor="rgba(34,197,94,0.08)",
        line=dict(color="rgba(0,0,0,0)"),
        name="Normal Range (±2σ)", showlegend=True, hoverinfo="skip",
    ))
    # AQI line
    line_colors = [aqi_meta(v)[1] for v in history]
    fig_a.add_trace(go.Scatter(
        x=timestamps, y=history,
        mode="lines",
        line=dict(color="rgba(255,255,255,.7)", width=2),
        name="AQI History",
        hovertemplate="<b>%{x}</b><br>AQI: %{y}<extra></extra>",
    ))
    # Anomaly markers with labels
    if anomalies:
        for a in anomalies:
            sev_color = "#ef4444" if a["severity"]=="critical" else "#f97316" if a["severity"]=="high" else "#eab308"
            fig_a.add_trace(go.Scatter(
                x=[timestamps[a["index"]]],
                y=[a["value"]],
                mode="markers+text",
                marker=dict(color=sev_color, size=16, symbol="x",
                            line=dict(width=3, color="white")),
                text=[f"⚠️ {a['severity'].upper()}<br>Z={a['z_score']}"],
                textposition="top center",
                textfont=dict(color=sev_color, size=10),
                name=f"{a['severity'].title()} Anomaly",
                showlegend=False,
                hovertemplate=(f"<b>ANOMALY DETECTED</b><br>"
                               f"Time: %{{x}}<br>AQI: {a['value']:.0f}<br>"
                               f"Baseline: {a['baseline']}<br>"
                               f"Z-Score: {a['z_score']}<br>"
                               f"Change: {a['pct_change']:+.0f}%<br>"
                               f"Severity: {a['severity'].upper()}<extra></extra>"),
            ))

    fig_a.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font_color="rgba(255,255,255,.8)", height=400,
        margin=dict(l=0,r=0,t=10,b=0),
        xaxis=dict(gridcolor="rgba(255,255,255,.06)", tickangle=-45,
                   tickfont=dict(size=8,color="rgba(255,255,255,.6)"), nticks=12,
                   linecolor="rgba(255,255,255,.1)"),
        yaxis=dict(gridcolor="rgba(255,255,255,.06)",
                   tickfont=dict(color="rgba(255,255,255,.6)"),
                   linecolor="rgba(255,255,255,.1)", title="AQI",
                   title_font=dict(color="rgba(255,255,255,.5)")),
        hovermode="x unified",
        legend=dict(bgcolor="rgba(0,0,0,.3)", font=dict(color="rgba(255,255,255,.8)"),
                    bordercolor="rgba(255,255,255,.1)", borderwidth=1),
    )
    st.plotly_chart(fig_a, use_container_width=True)

    # Anomaly cards
    if anomalies:
        st.markdown(
            f'<p style="color:#ef4444;font-weight:700;margin-bottom:.6rem;">'
            f'⚠️ {len(anomalies)} anomalies detected in last 48 hours</p>',
            unsafe_allow_html=True)
        an_html = '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.5rem;">'
        for a in anomalies[:6]:
            sev_color = "#ef4444" if a["severity"]=="critical" else "#f97316" if a["severity"]=="high" else "#eab308"
            direction_icon = "📈" if a["direction"]=="spike" else "📉"
            an_html += (
                f'<div style="background:{sev_color}18;border:1px solid {sev_color}55;'
                f'border-radius:12px;padding:.9rem;">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:.4rem;">'
                f'<span style="color:{sev_color};font-weight:700;font-size:.8rem;text-transform:uppercase;">'
                f'{a["severity"]}</span>'
                f'<span style="font-size:1.1rem;">{direction_icon}</span></div>'
                f'<div style="color:white;font-size:1.3rem;font-weight:800;">AQI {a["value"]:.0f}</div>'
                f'<div style="color:rgba(255,255,255,.6);font-size:.75rem;margin-top:.3rem;">'
                f'Baseline: <b style="color:white;">{a["baseline"]}</b></div>'
                f'<div style="color:rgba(255,255,255,.6);font-size:.75rem;">'
                f'Z-Score: <b style="color:{sev_color};">{a["z_score"]}</b> &nbsp; '
                f'Change: <b style="color:{sev_color};">{a["pct_change"]:+.0f}%</b></div>'
                f'<div style="background:rgba(255,255,255,.08);border-radius:4px;height:4px;margin-top:.5rem;">'
                f'<div style="width:{min(100,a["z_score"]/4*100):.0f}%;background:{sev_color};height:4px;border-radius:4px;"></div>'
                f'</div></div>')
        an_html += "</div>"
        st.markdown(an_html, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:rgba(34,197,94,.1);border:1px solid rgba(34,197,94,.3);
                    border-radius:14px;padding:1.2rem;text-align:center;">
            <div style="font-size:2rem;">✅</div>
            <div style="color:#22c55e;font-weight:700;margin:.3rem 0;">No Anomalies Detected</div>
            <div style="color:rgba(255,255,255,.5);font-size:.85rem;">
                Air quality has been stable in the last 48 hours
            </div>
        </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<p class="section-title">🌐 SAFAR — System of Air Quality & Weather Forecasting</p>', unsafe_allow_html=True)
    st.markdown('<p style="color:rgba(255,255,255,.5);font-size:.85rem;margin-bottom:1rem;">Official Indian government AQI system by IIT Mumbai & Ministry of Earth Sciences</p>', unsafe_allow_html=True)

    safar_cities = list(["Delhi","Mumbai","Pune","Ahmedabad","Chennai"])
    col_s, _ = st.columns([1, 2])
    with col_s:
        safar_city = st.selectbox("Select SAFAR city", safar_cities, key="safar_city_sel")

    if st.button("🌐 Fetch SAFAR Data", use_container_width=False):
        with st.spinner(f"Fetching SAFAR data for {safar_city}…"):
            safar_data = fetch_safar(safar_city)
        st.session_state["safar_data"] = safar_data
        st.session_state["safar_city_name"] = safar_city

    safar = st.session_state.get("safar_data")
    safar_name = st.session_state.get("safar_city_name", "")

    if safar:
        s_aqi = safar.get("aqi") or 0
        s_cat, s_color, s_emo = aqi_meta(int(s_aqi)) if s_aqi else ("N/A","#667eea","🌍")

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                f'<div class="metric-tile">'
                f'<div style="font-size:2rem;">{s_emo}</div>'
                f'<div class="val" style="color:{s_color};">{s_aqi}</div>'
                f'<div class="lbl">SAFAR AQI — {safar_name}</div>'
                f'</div>', unsafe_allow_html=True)
        with c2:
            pm25 = safar.get("pm25","—")
            st.markdown(
                f'<div class="metric-tile">'
                f'<div style="font-size:2rem;">🔴</div>'
                f'<div class="val">{pm25}</div>'
                f'<div class="lbl">PM2.5 μg/m³</div>'
                f'</div>', unsafe_allow_html=True)
        with c3:
            pm10 = safar.get("pm10","—")
            st.markdown(
                f'<div class="metric-tile">'
                f'<div style="font-size:2rem;">🟠</div>'
                f'<div class="val">{pm10}</div>'
                f'<div class="lbl">PM10 μg/m³</div>'
                f'</div>', unsafe_allow_html=True)

        st.markdown(
            f'<div style="background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);'
            f'border-radius:12px;padding:.7rem 1rem;margin-top:.8rem;'
            f'color:rgba(255,255,255,.5);font-size:.8rem;">'
            f'📡 Source: {safar.get("source","SAFAR/WAQI")}</div>',
            unsafe_allow_html=True)
    else:
        # SAFAR info cards
        st.markdown('<p style="color:rgba(255,255,255,.6);font-size:.88rem;margin-bottom:.8rem;">About SAFAR</p>', unsafe_allow_html=True)
        info_items = [
            ("🏛️", "Government System", "Operated by Ministry of Earth Sciences, Govt. of India"),
            ("🔬", "IIT Mumbai", "Developed by Indian Institute of Tropical Meteorology"),
            ("📡", "Real Stations", "Ground-based monitoring + satellite data fusion"),
            ("🔮", "3-Day Forecast", "Provides 72-hour AQI forecast for major cities"),
            ("🌡️", "Multi-Pollutant", "Tracks PM2.5, PM10, NO2, CO, O3, SO2"),
            ("🏙️", "5 Cities", "Delhi, Mumbai, Pune, Ahmedabad, Chennai"),
        ]
        info_html = '<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;">'
        for icon, title, desc in info_items:
            info_html += (
                f'<div style="background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);'
                f'border-radius:14px;padding:1rem;">'
                f'<div style="font-size:1.5rem;margin-bottom:.4rem;">{icon}</div>'
                f'<div style="color:white;font-weight:600;font-size:.88rem;margin-bottom:.2rem;">{title}</div>'
                f'<div style="color:rgba(255,255,255,.4);font-size:.76rem;">{desc}</div>'
                f'</div>')
        info_html += "</div>"
        st.markdown(info_html, unsafe_allow_html=True)
        st.info("👆 Select a city and click **Fetch SAFAR Data** to get official government AQI")

# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<p class="section-title">🌅 Morning Digest</p>', unsafe_allow_html=True)

    import numpy as np
    factors = [0.82,0.80,0.78,0.76,0.78,0.85,0.95,1.18,1.22,1.15,1.05,1.00,
               0.98,0.97,1.00,1.05,1.10,1.14,1.18,1.15,1.10,1.05,0.95,0.88]
    today_forecast = [max(10, min(500, round(aqi * f * np.random.uniform(0.97,1.03), 0)))
                      for f in factors]
    digest = morning_digest(aqi, place, today_forecast)

    if digest:
        _, d_color, d_emo = aqi_meta(digest["current"])
        _, p_color, _ = aqi_meta(digest["peak_aqi"])
        _, b_color, _ = aqi_meta(digest["best_aqi"])

        st.markdown(
            f'<div style="background:linear-gradient(135deg,rgba(102,126,234,.2),rgba(118,75,162,.2));'
            f'border:1px solid rgba(102,126,234,.3);border-radius:24px;padding:2rem;'
            f'margin-bottom:1.5rem;animation:fadeUp .5s ease;">'
            f'<div style="font-size:.8rem;color:rgba(255,255,255,.4);margin-bottom:.3rem;">'
            f'🌅 Good Morning! Here\'s your air quality digest for</div>'
            f'<div style="font-size:1.1rem;font-weight:700;color:white;margin-bottom:1rem;">'
            f'{digest["date"]} • 📍 {digest["place"]}</div>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;">'
            f'<div style="text-align:center;">'
            f'<div style="font-size:2.5rem;">{d_emo}</div>'
            f'<div style="font-size:2rem;font-weight:900;color:{d_color};">{digest["current"]}</div>'
            f'<div style="color:rgba(255,255,255,.5);font-size:.78rem;">Current AQI</div></div>'
            f'<div style="text-align:center;">'
            f'<div style="font-size:2.5rem;">📈</div>'
            f'<div style="font-size:2rem;font-weight:900;color:{p_color};">{digest["peak_aqi"]:.0f}</div>'
            f'<div style="color:rgba(255,255,255,.5);font-size:.78rem;">Peak at {digest["peak_hour"]}</div></div>'
            f'<div style="text-align:center;">'
            f'<div style="font-size:2.5rem;">📉</div>'
            f'<div style="font-size:2rem;font-weight:900;color:{b_color};">{digest["best_aqi"]:.0f}</div>'
            f'<div style="color:rgba(255,255,255,.5);font-size:.78rem;">Best at {digest["best_hour"]}</div></div>'
            f'</div>'
            f'<div style="margin-top:1.2rem;background:rgba(255,255,255,.08);border-radius:12px;'
            f'padding:.8rem 1rem;color:white;font-size:.9rem;">'
            f'💡 {digest["advice"]}</div>'
            f'</div>', unsafe_allow_html=True)

        # Today's hourly mini chart
        hours_lbl = [f"{h:02d}:00" for h in range(24)]
        clrs = [aqi_meta(v)[1] for v in today_forecast]
        fig_d = go.Figure()
        fig_d.add_trace(go.Bar(
            x=hours_lbl, y=today_forecast,
            marker_color=clrs,
            hovertemplate="<b>%{x}</b><br>AQI: %{y}<extra></extra>",
        ))
        fig_d.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="rgba(255,255,255,.6)", height=220,
            margin=dict(l=0,r=0,t=10,b=0),
            xaxis=dict(gridcolor="rgba(255,255,255,.04)", tickangle=-45, tickfont=dict(size=8)),
            yaxis=dict(gridcolor="rgba(255,255,255,.04)"),
            title=dict(text="Today's Hourly Forecast", font=dict(color="white",size=13)),
        )
        st.plotly_chart(fig_d, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<p class="section-title">📍 Nearest Monitoring Station</p>', unsafe_allow_html=True)

    station  = st.session_state.get("aqi_station", "—")
    s_lat    = st.session_state.get("station_lat")
    s_lon    = st.session_state.get("station_lon")
    source   = st.session_state.get("aqi_source", "WAQI")

    st.markdown(
        f'<div style="background:rgba(102,126,234,.15);border:1px solid rgba(102,126,234,.35);'
        f'border-radius:16px;padding:1.5rem;margin-bottom:1rem;">'
        f'<div style="font-size:.75rem;color:rgba(255,255,255,.4);margin-bottom:.3rem;">Nearest Station</div>'
        f'<div style="font-size:1.3rem;font-weight:700;color:white;margin-bottom:.5rem;">{station}</div>'
        f'<div style="display:flex;gap:1.5rem;">'
        f'<div><span style="color:rgba(255,255,255,.4);font-size:.78rem;">Latitude</span>'
        f'<div style="color:white;font-weight:600;">{f"{s_lat:.4f}°N" if s_lat else "—"}</div></div>'
        f'<div><span style="color:rgba(255,255,255,.4);font-size:.78rem;">Longitude</span>'
        f'<div style="color:white;font-weight:600;">{f"{s_lon:.4f}°E" if s_lon else "—"}</div></div>'
        f'<div><span style="color:rgba(255,255,255,.4);font-size:.78rem;">Data Source</span>'
        f'<div style="color:#a78bfa;font-weight:600;">{source}</div></div>'
        f'</div></div>', unsafe_allow_html=True)

    # Map of station
    if s_lat and s_lon:
        import pandas as pd
        df_map = pd.DataFrame({"lat":[s_lat],"lon":[s_lon],"station":[station],"aqi":[aqi]})
        fig_map = go.Figure(go.Scattermapbox(
            lat=df_map["lat"], lon=df_map["lon"],
            mode="markers",
            marker=dict(size=18, color=color, opacity=0.9),
            text=df_map.apply(lambda r: f"{r['station']}<br>AQI: {r['aqi']}", axis=1),
            hoverinfo="text",
        ))
        fig_map.update_layout(
            mapbox=dict(style="carto-darkmatter", center=dict(lat=s_lat, lon=s_lon), zoom=11),
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0,r=0,t=0,b=0),
            height=380,
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info("Go to **Dashboard** and detect your location to see the station map.")

    # Station network info
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p style="color:rgba(255,255,255,.6);font-size:.85rem;margin-bottom:.6rem;">🌐 Monitoring Networks in India</p>', unsafe_allow_html=True)
    networks = [
        ("CPCB", "Central Pollution Control Board", "700+ stations", "#22c55e"),
        ("SAFAR", "System of Air Quality & Weather Forecasting", "5 cities", "#667eea"),
        ("WAQI", "World Air Quality Index (aggregator)", "Global", "#a78bfa"),
        ("State PCBs", "State Pollution Control Boards", "Varies by state", "#eab308"),
    ]
    net_html = '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:.6rem;">'
    for name, desc, coverage, clr in networks:
        net_html += (
            f'<div style="background:rgba(255,255,255,.05);border:1px solid {clr}33;'
            f'border-radius:12px;padding:.9rem;">'
            f'<div style="color:{clr};font-weight:700;font-size:.9rem;">{name}</div>'
            f'<div style="color:rgba(255,255,255,.55);font-size:.78rem;margin:.2rem 0;">{desc}</div>'
            f'<div style="color:rgba(255,255,255,.3);font-size:.72rem;">Coverage: {coverage}</div>'
            f'</div>')
    net_html += "</div>"
    st.markdown(net_html, unsafe_allow_html=True)
