"""
Health Advisory — Advanced personalized with AQI-based alerts, exposure tracker, tips
"""
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime

def aqi_meta(aqi):
    if aqi <= 50:   return "Good",        "#22c55e"
    if aqi <= 100:  return "Satisfactory","#84cc16"
    if aqi <= 200:  return "Moderate",    "#eab308"
    if aqi <= 300:  return "Poor",        "#f97316"
    if aqi <= 400:  return "Very Poor",   "#ef4444"
    return               "Severe",        "#7f1d1d"

def risk_score(aqi, age, conds):
    base = next(v for (lo,hi),v in {(0,50):1,(51,100):2,(101,200):3,(201,300):4,(301,500):5}.items() if lo<=aqi<=hi)
    if age < 5:   base *= 1.8
    elif age < 12: base *= 1.5
    elif age > 70: base *= 1.6
    elif age > 60: base *= 1.4
    base *= 1 + len(conds) * 0.35
    return min(10, round(base, 1))

# ── Page ──────────────────────────────────────────────────────────────────────
aqi  = st.session_state.get("calculated_aqi") or 150
place = st.session_state.get("display_place", "—")
cat, color = aqi_meta(aqi)

st.markdown(
    f'<div style="margin-bottom:1.5rem;">'
    f'<h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">Health Advisory</h1>'
    f'<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">'
    f'Personalized recommendations • 📍 {place}</p></div>',
    unsafe_allow_html=True)

# ── Profile + main ────────────────────────────────────────────────────────────
col_profile, col_main = st.columns([1, 2.8])

with col_profile:
    st.markdown('<p style="color:white;font-weight:700;font-size:.95rem;margin-bottom:.8rem;">👤 Your Profile</p>', unsafe_allow_html=True)
    age = st.number_input("Age", 1, 120, 30)
    st.markdown("<p style='color:rgba(255,255,255,.55);font-size:.82rem;margin:.6rem 0 .3rem;'>Health Conditions</p>", unsafe_allow_html=True)
    conds = []
    if st.checkbox("🫁 Asthma"):        conds.append("asthma")
    if st.checkbox("❤️ Heart Disease"): conds.append("heart")
    if st.checkbox("💉 Diabetes"):      conds.append("diabetes")
    if st.checkbox("🫁 COPD"):          conds.append("copd")
    if st.checkbox("🤰 Pregnant"):      conds.append("pregnancy")
    if st.checkbox("👶 Child (<12)"):   conds.append("child")
    if st.checkbox("👴 Senior (>65)"):  conds.append("senior")

    score = risk_score(aqi, age, conds)
    sc = "#22c55e" if score<=3 else "#eab308" if score<=6 else "#ef4444"
    risk_label = "Low Risk" if score<=3 else "Moderate Risk" if score<=6 else "High Risk"

    # Risk gauge
    fig_r = go.Figure(go.Indicator(
        mode="gauge+number", value=score,
        number={"font":{"color":sc,"size":32},"suffix":"/10"},
        gauge={
            "axis":{"range":[0,10],"tickcolor":"rgba(255,255,255,.3)",
                    "tickfont":{"color":"rgba(255,255,255,.3)","size":9}},
            "bar":{"color":sc,"thickness":.3},
            "bgcolor":"rgba(0,0,0,0)","borderwidth":0,
            "steps":[
                {"range":[0,3],  "color":"rgba(34,197,94,.2)"},
                {"range":[3,6],  "color":"rgba(234,179,8,.2)"},
                {"range":[6,10], "color":"rgba(239,68,68,.2)"},
            ],
        }))
    fig_r.update_layout(height=180,margin=dict(l=10,r=10,t=10,b=10),
                        paper_bgcolor="rgba(0,0,0,0)",font_color="white")
    st.plotly_chart(fig_r, use_container_width=True)
    st.markdown(
        f'<div style="text-align:center;background:{sc}18;border:1px solid {sc}44;'
        f'border-radius:10px;padding:.5rem;color:{sc};font-weight:700;font-size:.88rem;">'
        f'{risk_label}</div>', unsafe_allow_html=True)

with col_main:
    # AQI banner
    st.markdown(
        f'<div style="background:linear-gradient(135deg,{color}22,{color}0a);'
        f'border:1px solid {color}55;border-radius:20px;padding:1.2rem 1.5rem;'
        f'display:flex;align-items:center;gap:1.5rem;margin-bottom:1rem;">'
        f'<div style="font-size:3rem;">{"😊" if aqi<=50 else "🙂" if aqi<=100 else "😐" if aqi<=200 else "😷" if aqi<=300 else "🤢"}</div>'
        f'<div><div style="font-size:.75rem;color:rgba(255,255,255,.4);">Current AQI</div>'
        f'<div style="font-size:2.5rem;font-weight:900;color:{color};line-height:1;">{aqi}</div>'
        f'<div style="font-size:.9rem;color:{color};font-weight:600;">{cat}</div></div>'
        f'</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏃 Activities","😷 Protection","⚕️ Conditions","🐕 Pets","📊 Exposure"])

    with tab1:
        st.markdown('<p style="color:rgba(255,255,255,.6);font-size:.85rem;margin-bottom:.8rem;">Activity safety based on current AQI</p>', unsafe_allow_html=True)
        activities = [
            ("🏃 Running",    [1,1,0.5,0,0,0]),
            ("🚴 Cycling",    [1,1,0.5,0,0,0]),
            ("🚶 Walking",    [1,1,1,0.5,0,0]),
            ("🧘 Yoga",       [1,1,1,0.5,0.3,0]),
            ("⚽ Sports",     [1,1,0.5,0,0,0]),
            ("🏋️ Gym",        [1,1,1,1,1,1]),
            ("🌳 Gardening",  [1,1,0.7,0.3,0,0]),
            ("🚗 Commute",    [1,1,1,0.7,0.5,0.3]),
        ]
        bands = [50,100,200,300,400,500]
        band = next((i for i,b in enumerate(bands) if aqi<=b), 5)
        act_html = '<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:.5rem;">'
        for act, safety in activities:
            s = safety[band]
            clr = "#22c55e" if s>=0.8 else "#eab308" if s>=0.4 else "#ef4444"
            lbl = "✅ Safe" if s>=0.8 else "⚠️ Caution" if s>=0.4 else "🚫 Avoid"
            pct = int(s*100)
            act_html += (
                f'<div style="background:rgba(255,255,255,.05);border:1px solid {clr}33;'
                f'border-radius:12px;padding:.8rem;">'
                f'<div style="display:flex;justify-content:space-between;margin-bottom:.4rem;">'
                f'<span style="color:white;font-size:.85rem;">{act}</span>'
                f'<span style="color:{clr};font-size:.8rem;font-weight:600;">{lbl}</span></div>'
                f'<div style="background:rgba(255,255,255,.08);border-radius:4px;height:5px;">'
                f'<div style="width:{pct}%;background:{clr};height:5px;border-radius:4px;"></div>'
                f'</div></div>')
        act_html += "</div>"
        st.markdown(act_html, unsafe_allow_html=True)

        # Best exercise hours chart
        st.markdown("<br>", unsafe_allow_html=True)
        hours = list(range(24))
        factors = [0.82,0.80,0.78,0.76,0.78,0.85,0.95,1.18,1.22,1.15,1.05,1.00,
                   0.98,0.97,1.00,1.05,1.10,1.14,1.18,1.15,1.10,1.05,0.95,0.88]
        hourly = [max(10, min(500, round(aqi * f, 0))) for f in factors]
        clrs = [aqi_meta(v)[1] for v in hourly]
        fig_h = go.Figure()
        fig_h.add_trace(go.Bar(x=[f"{h:02d}:00" for h in hours], y=hourly,
                               marker_color=clrs, hovertemplate="<b>%{x}</b><br>AQI: %{y}<extra></extra>"))
        fig_h.add_hline(y=100, line_dash="dot", line_color="#22c55e", opacity=0.5,
                        annotation_text="Safe for exercise", annotation_font_color="#22c55e")
        fig_h.update_layout(
            title=dict(text="Best Hours to Exercise", font=dict(color="white",size=13)),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="rgba(255,255,255,.6)", height=220,
            margin=dict(l=0,r=0,t=30,b=0),
            xaxis=dict(gridcolor="rgba(255,255,255,.04)", tickangle=-45, tickfont=dict(size=8)),
            yaxis=dict(gridcolor="rgba(255,255,255,.04)"),
        )
        st.plotly_chart(fig_h, use_container_width=True)

    with tab2:
        col_a, col_b = st.columns(2)
        with col_a:
            mask_type  = "N95/N99 Required" if aqi>200 else "Surgical Mask" if aqi>100 else "Not Needed"
            mask_color = "#ef4444" if aqi>200 else "#eab308" if aqi>100 else "#22c55e"
            st.markdown(
                f'<div style="background:{mask_color}18;border:1px solid {mask_color}44;'
                f'border-radius:16px;padding:1.5rem;text-align:center;">'
                f'<div style="font-size:2.5rem;">😷</div>'
                f'<div style="color:white;font-weight:700;margin:.5rem 0;">Mask Advisory</div>'
                f'<div style="color:{mask_color};font-size:1rem;font-weight:700;">{mask_type}</div>'
                f'<div style="color:rgba(255,255,255,.4);font-size:.78rem;margin-top:.4rem;">'
                f'{"Wear whenever outdoors" if aqi>100 else "Air quality is acceptable"}</div>'
                f'</div>', unsafe_allow_html=True)
        with col_b:
            win_advice = "Open freely" if aqi<=100 else "Early morning only" if aqi<=200 else "Keep closed"
            purifier   = "Not needed" if aqi<=100 else "Recommended" if aqi<=200 else "Run continuously"
            win_color  = "#22c55e" if aqi<=100 else "#eab308" if aqi<=200 else "#ef4444"
            st.markdown(
                f'<div style="background:{win_color}18;border:1px solid {win_color}44;'
                f'border-radius:16px;padding:1.5rem;text-align:center;">'
                f'<div style="font-size:2.5rem;">🪟</div>'
                f'<div style="color:white;font-weight:700;margin:.5rem 0;">Ventilation</div>'
                f'<div style="color:{win_color};font-size:1rem;font-weight:700;">{win_advice}</div>'
                f'<div style="color:rgba(255,255,255,.4);font-size:.78rem;margin-top:.4rem;">'
                f'Air purifier: {purifier}</div>'
                f'</div>', unsafe_allow_html=True)

        # Protection effectiveness
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p style="color:rgba(255,255,255,.6);font-size:.85rem;margin-bottom:.6rem;">🛡️ Protection Effectiveness</p>', unsafe_allow_html=True)
        protections = [("N99 Respirator",95,"#22c55e"),("N95 Mask",85,"#84cc16"),
                       ("Air Purifier (HEPA)",80,"#eab308"),("Surgical Mask",60,"#f97316"),
                       ("Cloth Mask",30,"#ef4444"),("No Protection",0,"#7f1d1d")]
        for name, pct, clr in protections:
            st.markdown(
                f'<div style="display:flex;align-items:center;gap:.8rem;margin-bottom:.4rem;">'
                f'<span style="color:rgba(255,255,255,.7);font-size:.82rem;width:160px;">{name}</span>'
                f'<div style="flex:1;background:rgba(255,255,255,.08);border-radius:4px;height:8px;">'
                f'<div style="width:{pct}%;background:{clr};height:8px;border-radius:4px;"></div></div>'
                f'<span style="color:{clr};font-size:.8rem;font-weight:600;width:35px;">{pct}%</span>'
                f'</div>', unsafe_allow_html=True)

    with tab3:
        advice_map = {
            "asthma":   ("🫁","Asthma","Keep rescue inhaler accessible. Avoid outdoor exercise when AQI > 100. Monitor peak flow daily."),
            "heart":    ("❤️","Heart Disease","Limit physical exertion. Avoid rush-hour commutes. Keep medications handy. Monitor BP."),
            "diabetes": ("💉","Diabetes","Pollution can affect blood sugar. Monitor levels more frequently. Stay hydrated."),
            "copd":     ("🫁","COPD","Use bronchodilator as prescribed. Avoid all outdoor exposure. Pulmonary rehab indoors only."),
            "pregnancy":("🤰","Pregnancy","Extra precautions needed. Avoid outdoor exposure > 30 min. Consult doctor if discomfort."),
            "child":    ("👶","Children","More vulnerable than adults. Keep indoors when AQI > 100. Watch for coughing/wheezing."),
            "senior":   ("👴","Seniors","Higher risk of cardiovascular effects. Limit outdoor time. Regular health monitoring."),
        }
        if conds:
            for c in conds:
                icon, title, msg = advice_map.get(c, ("⚠️","Alert","Take extra precautions."))
                clr = "#ef4444" if aqi > 200 else "#eab308" if aqi > 100 else "#22c55e"
                st.markdown(
                    f'<div style="background:{clr}12;border:1px solid {clr}33;'
                    f'border-radius:14px;padding:1rem;margin-bottom:.6rem;'
                    f'display:flex;gap:.8rem;align-items:flex-start;">'
                    f'<span style="font-size:1.8rem;">{icon}</span>'
                    f'<div><div style="color:white;font-weight:700;margin-bottom:.3rem;">{title}</div>'
                    f'<div style="color:rgba(255,255,255,.7);font-size:.85rem;">{msg}</div></div>'
                    f'</div>', unsafe_allow_html=True)
        else:
            st.info("Select health conditions in your profile to see personalized alerts.")

        # General AQI health impact
        st.markdown("<br>", unsafe_allow_html=True)
        impacts = [
            ("Eyes",    "No irritation" if aqi<=100 else "Mild irritation" if aqi<=200 else "Significant irritation"),
            ("Throat",  "Normal"        if aqi<=100 else "Mild dryness"    if aqi<=200 else "Irritation/cough"),
            ("Lungs",   "Normal"        if aqi<=100 else "Mild strain"     if aqi<=200 else "Breathing difficulty"),
            ("Heart",   "Normal"        if aqi<=100 else "Mild stress"     if aqi<=200 else "Increased risk"),
            ("Skin",    "Normal"        if aqi<=100 else "Mild dryness"    if aqi<=200 else "Irritation possible"),
        ]
        st.markdown('<p style="color:rgba(255,255,255,.6);font-size:.85rem;margin-bottom:.6rem;">🩺 Body Impact at AQI {}</p>'.format(aqi), unsafe_allow_html=True)
        for organ, impact in impacts:
            imp_clr = "#22c55e" if aqi<=100 else "#eab308" if aqi<=200 else "#ef4444"
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;padding:.5rem .8rem;'
                f'background:rgba(255,255,255,.04);border-radius:10px;margin-bottom:.3rem;">'
                f'<span style="color:rgba(255,255,255,.7);font-size:.85rem;">🔹 {organ}</span>'
                f'<span style="color:{imp_clr};font-size:.82rem;font-weight:500;">{impact}</span>'
                f'</div>', unsafe_allow_html=True)

    with tab4:
        pet_safe  = aqi <= 100
        pet_color = "#22c55e" if pet_safe else "#eab308" if aqi<=200 else "#ef4444"
        pet_msg   = "Normal walks safe" if pet_safe else "Short walks (10-15 min)" if aqi<=200 else "Bathroom breaks only"
        st.markdown(
            f'<div style="background:{pet_color}18;border:1px solid {pet_color}44;'
            f'border-radius:20px;padding:2rem;text-align:center;margin-bottom:1rem;">'
            f'<div style="font-size:3.5rem;">{"🐕" if pet_safe else "⚠️"}</div>'
            f'<div style="color:white;font-weight:700;font-size:1.1rem;margin:.5rem 0;">Pet Walk Safety</div>'
            f'<div style="color:{pet_color};font-size:1rem;font-weight:600;">{pet_msg}</div>'
            f'</div>', unsafe_allow_html=True)
        pet_tips = [
            ("Walk Duration",  "Normal" if aqi<=100 else "10-15 min" if aqi<=200 else "Minimal"),
            ("Outdoor Play",   "Safe"   if aqi<=100 else "Avoid"     if aqi>200  else "Limited"),
            ("Water",          "Always provide fresh water after walks"),
            ("Paws",           "Wipe paws after outdoor exposure"),
            ("Signs to watch", "Coughing, lethargy, breathing difficulty"),
        ]
        for lbl, val in pet_tips:
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;padding:.55rem .8rem;'
                f'background:rgba(255,255,255,.04);border-radius:10px;margin-bottom:.35rem;">'
                f'<span style="color:rgba(255,255,255,.6);font-size:.84rem;">{lbl}</span>'
                f'<span style="color:white;font-size:.84rem;font-weight:500;">{val}</span>'
                f'</div>', unsafe_allow_html=True)

    with tab5:
        st.markdown('<p style="color:rgba(255,255,255,.6);font-size:.85rem;margin-bottom:.8rem;">Track your daily air pollution exposure</p>', unsafe_allow_html=True)
        col_a, col_b, col_c = st.columns(3)
        with col_a: exp_aqi = st.number_input("AQI during exposure", 0, 500, int(aqi))
        with col_b: exp_dur = st.number_input("Duration (minutes)", 0, 480, 60)
        with col_c:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("➕ Add Event", use_container_width=True):
                if "exposure_log" not in st.session_state:
                    st.session_state["exposure_log"] = []
                st.session_state["exposure_log"].append({
                    "time": datetime.now().strftime("%H:%M"),
                    "aqi":  exp_aqi, "mins": exp_dur,
                })
                st.rerun()

        log = st.session_state.get("exposure_log", [])
        if log:
            total_exp = sum(r["aqi"] * r["mins"] / 60 for r in log)
            total_hrs = sum(r["mins"] for r in log) / 60
            avg_exp   = total_exp / total_hrs if total_hrs else 0
            exp_color = "#22c55e" if avg_exp<=100 else "#eab308" if avg_exp<=200 else "#ef4444"

            m1,m2,m3 = st.columns(3)
            with m1: st.metric("Exposure Index", f"{total_exp:.0f}")
            with m2: st.metric("Avg AQI",        f"{avg_exp:.0f}")
            with m3: st.metric("Total Hours",    f"{total_hrs:.1f}h")

            # Exposure bar chart
            df_log = pd.DataFrame(log)
            fig_e = go.Figure(go.Bar(
                x=df_log["time"], y=df_log["aqi"],
                marker_color=[aqi_meta(v)[1] for v in df_log["aqi"]],
                text=df_log["aqi"], textposition="outside",
                textfont=dict(color="white"),
            ))
            fig_e.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font_color="rgba(255,255,255,.6)", height=200,
                margin=dict(l=0,r=0,t=10,b=0),
                xaxis=dict(gridcolor="rgba(255,255,255,.04)"),
                yaxis=dict(gridcolor="rgba(255,255,255,.04)"),
            )
            st.plotly_chart(fig_e, use_container_width=True)

            col_dl, col_cl = st.columns(2)
            with col_cl:
                if st.button("🗑️ Clear Log", use_container_width=True):
                    st.session_state["exposure_log"] = []
                    st.rerun()
            with col_dl:
                csv = pd.DataFrame(log).to_csv(index=False)
                st.download_button("⬇️ Export Log", csv, "exposure_log.csv", "text/csv", use_container_width=True)
        else:
            st.markdown('<div style="text-align:center;padding:2rem;color:rgba(255,255,255,.3);">No events yet. Add your first exposure event above.</div>', unsafe_allow_html=True)
