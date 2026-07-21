# profile

"""
User Profile Page — edit preferences, health conditions, alert settings
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.auth import update_user_profile

uname   = st.session_state.get("username","")
profile = st.session_state.get("user_profile", {})

st.markdown(
    '<div style="margin-bottom:1.5rem;">'
    '<h1 style="color:white;font-size:2rem;font-weight:800;margin:0;">👤 My Profile</h1>'
    '<p style="color:rgba(255,255,255,.4);margin:0;font-size:.88rem;">Manage your preferences and health settings</p>'
    '</div>', unsafe_allow_html=True)

col_l, col_r = st.columns([1, 1.5])

with col_l:
    # Avatar card
    avatar = uname[0].upper() if uname else "U"
    st.markdown(
        f'<div style="background:linear-gradient(135deg,rgba(102,126,234,.2),rgba(118,75,162,.2));'
        f'border:1px solid rgba(102,126,234,.3);border-radius:24px;padding:2rem;text-align:center;">'
        f'<div style="width:80px;height:80px;border-radius:50%;'
        f'background:linear-gradient(135deg,#667eea,#764ba2);'
        f'display:flex;align-items:center;justify-content:center;'
        f'font-size:2rem;font-weight:800;color:white;margin:0 auto 1rem;">{avatar}</div>'
        f'<div style="color:white;font-size:1.2rem;font-weight:700;">{uname}</div>'
        f'<div style="color:rgba(255,255,255,.4);font-size:.82rem;margin-top:.3rem;">'
        f'{profile.get("email","")}</div>'
        f'<div style="color:rgba(255,255,255,.4);font-size:.78rem;margin-top:.2rem;">'
        f'Member since {profile.get("created_at","2026")[:10] if profile.get("created_at") else "2026"}</div>'
        f'</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Stats
    aqi = st.session_state.get("calculated_aqi")
    place = st.session_state.get("display_place","—")
    stats = [
        ("📍", "Location", place or "Not set"),
        ("🌡️", "Current AQI", str(aqi) if aqi else "—"),
        ("🔔", "Alert Threshold", str(st.session_state.get("alert_threshold",150))),
    ]
    for icon, lbl, val in stats:
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;padding:.55rem .8rem;'
            f'background:rgba(255,255,255,.05);border-radius:10px;margin-bottom:.35rem;">'
            f'<span style="color:rgba(255,255,255,.55);font-size:.84rem;">{icon} {lbl}</span>'
            f'<span style="color:white;font-size:.84rem;font-weight:500;">{val}</span>'
            f'</div>', unsafe_allow_html=True)

with col_r:
    st.markdown('<p style="color:rgba(255,255,255,.7);font-weight:600;margin-bottom:.8rem;">⚙️ Edit Preferences</p>', unsafe_allow_html=True)

    with st.form("profile_form"):
        age = st.number_input("Age", 1, 120, profile.get("age", 25))

        all_cities = ["Mumbai","Delhi","Bengaluru","Chennai","Kolkata","Hyderabad",
                      "Pune","Ahmedabad","Jaipur","Lucknow","Thane","Noida",
                      "Gurgaon","Chandigarh","Bhopal","Indore","Other"]
        cur_city = profile.get("city","Mumbai")
        city_idx = all_cities.index(cur_city) if cur_city in all_cities else 0
        home_city = st.selectbox("🏙️ Home City", all_cities, index=city_idx)

        alert_thr = st.select_slider(
            "🔔 Alert Threshold (AQI)",
            options=[50,100,150,200,250,300,400],
            value=profile.get("alert_threshold",150))

        st.markdown("<p style='color:rgba(255,255,255,.6);font-size:.85rem;margin:.8rem 0 .4rem;'>🏥 Health Conditions</p>", unsafe_allow_html=True)
        existing = profile.get("health_conditions","")
        conds = []
        c1, c2 = st.columns(2)
        with c1:
            if st.checkbox("🫁 Asthma",       value="asthma"    in existing): conds.append("asthma")
            if st.checkbox("❤️ Heart Disease", value="heart"     in existing): conds.append("heart")
            if st.checkbox("💉 Diabetes",      value="diabetes"  in existing): conds.append("diabetes")
        with c2:
            if st.checkbox("🫁 COPD",          value="copd"      in existing): conds.append("copd")
            if st.checkbox("🤰 Pregnant",      value="pregnancy" in existing): conds.append("pregnancy")
            if st.checkbox("👴 Senior (65+)",  value="senior"    in existing): conds.append("senior")

        st.markdown("<br>", unsafe_allow_html=True)
        saved = st.form_submit_button("💾 Save Changes", use_container_width=True)

        if saved:
            conds_str = ",".join(conds)
            update_user_profile(uname, age, home_city, alert_thr, conds_str)
            st.session_state["alert_threshold"] = alert_thr
            st.session_state["user_profile"] = {
                **profile, "age":age, "city":home_city,
                "alert_threshold":alert_thr, "health_conditions":conds_str
            }
            st.success("✅ Profile saved successfully!")

    # Danger zone
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("⚠️ Account Settings"):
        st.markdown('<p style="color:rgba(255,255,255,.5);font-size:.82rem;">Clear all cached data and session</p>', unsafe_allow_html=True)
        if st.button("🗑️ Clear Session Data", use_container_width=True):
            for k in ["calculated_aqi","display_place","aqi_station","forecast_df",
                      "weekly_df","search_results","iaqi_data","exposure_log","sim_result"]:
                st.session_state.pop(k, None)
            st.success("Session data cleared!")
            st.rerun()
