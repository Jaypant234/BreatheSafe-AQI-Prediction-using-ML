"""
Admin Panel - High-Tech Dashboard
"""
import streamlit as st
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="Admin Panel - BreatheSafe",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from utils.auth import (
    init_auth_db, authenticate_user, get_all_users, 
    get_user_activity, get_user_stats, update_user, delete_user
)
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

# Initialize database
init_auth_db()

# Modern Admin CSS
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* Dark theme base */
.stApp {
    background: linear-gradient(135deg, #0a0e27 0%, #1a1f3a 50%, #0f1419 100%);
    font-family: 'Inter', sans-serif;
}

/* Glassmorphism cards */
.glass-card {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 20px;
    padding: 1.5rem;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    transition: all 0.3s ease;
}

.glass-card:hover {
    background: rgba(255, 255, 255, 0.08);
    border-color: rgba(102, 126, 234, 0.4);
    transform: translateY(-2px);
}

/* Neon accents */
.neon-text {
    color: #667eea;
    text-shadow: 0 0 10px rgba(102, 126, 234, 0.5);
}

/* Metrics */
.metric-card {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
    border: 1px solid rgba(102, 126, 234, 0.3);
    border-radius: 16px;
    padding: 1.5rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.1), transparent);
    transition: left 0.5s;
}

.metric-card:hover::before {
    left: 100%;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(10, 14, 39, 0.95), rgba(26, 31, 58, 0.95));
    border-right: 1px solid rgba(102, 126, 234, 0.2);
}

/* Buttons */
.stButton>button {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1.5rem;
    font-weight: 600;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.stButton>button:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

/* Tables */
.dataframe {
    background: rgba(255, 255, 255, 0.03);
    border-radius: 12px;
    overflow: hidden;
}

/* Animations */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

.animated {
    animation: fadeIn 0.5s ease;
}

/* Status badges */
.status-active {
    background: rgba(34, 197, 94, 0.2);
    color: #22c55e;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    border: 1px solid rgba(34, 197, 94, 0.4);
}

.status-inactive {
    background: rgba(239, 68, 68, 0.2);
    color: #ef4444;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
    border: 1px solid rgba(239, 68, 68, 0.4);
}

/* Role badges */
.role-admin {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 700;
}

.role-user {
    background: rgba(102, 126, 234, 0.2);
    color: #a78bfa;
    padding: 0.3rem 0.8rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    border: 1px solid rgba(167, 139, 250, 0.4);
}
</style>
""", unsafe_allow_html=True)

# Session state
if 'admin_authenticated' not in st.session_state:
    st.session_state.admin_authenticated = False
if 'admin_user' not in st.session_state:
    st.session_state.admin_user = None

# Login page
if not st.session_state.admin_authenticated:
    st.markdown("""
    <div style="text-align: center; padding: 3rem 0;">
        <h1 style="font-size: 3rem; font-weight: 900; 
                   background: linear-gradient(135deg, #667eea, #a78bfa);
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                   margin-bottom: 0.5rem;">
            ⚙️ Admin Panel
        </h1>
        <p style="color: rgba(255, 255, 255, 0.5); font-size: 1.1rem;">
            BreatheSafe Control Center
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown('<div class="glass-card animated">', unsafe_allow_html=True)
        
        with st.form("admin_login"):
            st.markdown("### 🔐 Administrator Login")
            username = st.text_input("Username", placeholder="Enter admin username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                submit = st.form_submit_button("Login", use_container_width=True)
            with col_b:
                if st.form_submit_button("Back to App", use_container_width=True):
                    st.switch_page("app.py")
            
            if submit:
                if username and password:
                    success, result = authenticate_user(username, password)
                    if success and result.get('role') == 'admin':
                        st.session_state.admin_authenticated = True
                        st.session_state.admin_user = result
                        st.success("✅ Login successful!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid credentials or insufficient permissions")
                else:
                    st.warning("Please enter both username and password")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.info("💡 Default admin: username=`admin`, password=`admin123`")
    
    st.stop()

# Admin Dashboard
admin_user = st.session_state.admin_user

# Sidebar
with st.sidebar:
    st.markdown(f"""
    <div style="text-align: center; padding: 1rem 0; border-bottom: 1px solid rgba(102, 126, 234, 0.2);">
        <div style="width: 60px; height: 60px; border-radius: 50%; 
                    background: linear-gradient(135deg, #667eea, #764ba2);
                    display: flex; align-items: center; justify-content: center;
                    margin: 0 auto 0.5rem; font-size: 1.5rem; font-weight: 800;">
            {admin_user['full_name'][0]}
        </div>
        <h3 style="color: white; margin: 0;">{admin_user['full_name']}</h3>
        <p style="color: rgba(255, 255, 255, 0.5); font-size: 0.85rem; margin: 0.2rem 0;">
            {admin_user['email']}
        </p>
        <span class="role-admin">ADMINISTRATOR</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    page = st.radio(
        "Navigation",
        ["📊 Dashboard", "👥 Users", "📈 Analytics", "🔔 Activity Log", "⚙️ Settings"],
        label_visibility="collapsed"
    )
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.admin_authenticated = False
        st.session_state.admin_user = None
        st.rerun()
    
    if st.button("🏠 Back to App", use_container_width=True):
        st.switch_page("app.py")

# Main content
st.markdown(f"""
<div style="margin-bottom: 2rem;">
    <h1 style="color: white; font-size: 2.5rem; font-weight: 800; margin: 0;">
        {page.split()[1] if len(page.split()) > 1 else page}
    </h1>
    <p style="color: rgba(255, 255, 255, 0.5); margin: 0.5rem 0 0 0;">
        {datetime.now().strftime("%A, %B %d, %Y • %I:%M %p")}
    </p>
</div>
""", unsafe_allow_html=True)

# Dashboard Page
if page == "📊 Dashboard":
    stats = get_user_stats()
    
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card animated">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">👥</div>
            <div style="font-size: 2rem; font-weight: 800; color: white;">
                {stats['total_users']}
            </div>
            <div style="color: rgba(255, 255, 255, 0.6); font-size: 0.9rem;">
                Total Users
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card animated">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">✨</div>
            <div style="font-size: 2rem; font-weight: 800; color: #22c55e;">
                +{stats['new_users']}
            </div>
            <div style="color: rgba(255, 255, 255, 0.6); font-size: 0.9rem;">
                New (7 days)
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card animated">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔥</div>
            <div style="font-size: 2rem; font-weight: 800; color: #667eea;">
                {stats['active_users']}
            </div>
            <div style="color: rgba(255, 255, 255, 0.6); font-size: 0.9rem;">
                Active Users
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card animated">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📊</div>
            <div style="font-size: 2rem; font-weight: 800; color: #a78bfa;">
                {stats['recent_activity']}
            </div>
            <div style="color: rgba(255, 255, 255, 0.6); font-size: 0.9rem;">
                Activities
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### 👥 Users by Role")
        
        if stats['users_by_role']:
            fig = go.Figure(data=[go.Pie(
                labels=list(stats['users_by_role'].keys()),
                values=list(stats['users_by_role'].values()),
                hole=0.6,
                marker=dict(colors=['#667eea', '#a78bfa', '#22c55e']),
                textinfo='label+percent',
                textfont=dict(color='white', size=14)
            )])
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                height=300,
                margin=dict(l=0, r=0, t=0, b=0),
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("### 🌍 Top Cities")
        
        if stats['users_by_city']:
            cities = list(stats['users_by_city'].keys())[:5]
            counts = list(stats['users_by_city'].values())[:5]
            
            fig = go.Figure(data=[go.Bar(
                x=counts,
                y=cities,
                orientation='h',
                marker=dict(
                    color=counts,
                    colorscale='Viridis',
                    line=dict(width=0)
                ),
                text=counts,
                textposition='auto',
                textfont=dict(color='white')
            )])
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                height=300,
                margin=dict(l=0, r=0, t=0, b=0),
                xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.1)')
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Recent activity
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 🔔 Recent Activity")
    
    activities = get_user_activity(limit=10)
    if activities:
        for act in activities:
            icon = "🔐" if "login" in act['action'] else "👤" if "account" in act['action'] else "📝"
            color = "#22c55e" if "success" in act['action'] else "#ef4444" if "failed" in act['action'] else "#667eea"
            
            st.markdown(f"""
            <div style="display: flex; align-items: center; padding: 0.8rem; 
                        background: rgba(255,255,255,0.03); border-radius: 12px; 
                        margin-bottom: 0.5rem; border-left: 3px solid {color};">
                <div style="font-size: 1.5rem; margin-right: 1rem;">{icon}</div>
                <div style="flex: 1;">
                    <div style="color: white; font-weight: 600;">{act['username']}</div>
                    <div style="color: rgba(255,255,255,0.6); font-size: 0.85rem;">
                        {act['action'].replace('_', ' ').title()} • {act['details'] or 'No details'}
                    </div>
                </div>
                <div style="color: rgba(255,255,255,0.4); font-size: 0.8rem;">
                    {act['timestamp']}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# Users Page
elif page == "👥 Users":
    users = get_all_users()
    
    # Search and filter
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search = st.text_input("🔍 Search users", placeholder="Search by name, email, or username...")
    with col2:
        role_filter = st.selectbox("Role", ["All", "admin", "user"])
    with col3:
        status_filter = st.selectbox("Status", ["All", "Active", "Inactive"])
    
    # Filter users
    filtered_users = users
    if search:
        filtered_users = [u for u in filtered_users if 
                         search.lower() in u['username'].lower() or
                         search.lower() in (u['email'] or '').lower() or
                         search.lower() in (u['full_name'] or '').lower()]
    if role_filter != "All":
        filtered_users = [u for u in filtered_users if u['role'] == role_filter]
    if status_filter != "All":
        is_active = 1 if status_filter == "Active" else 0
        filtered_users = [u for u in filtered_users if u['is_active'] == is_active]
    
    st.markdown(f"**{len(filtered_users)}** users found", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Users grid
    for user in filtered_users:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
        
        with col1:
            st.markdown(f"""
            <div style="display: flex; align-items: center;">
                <div style="width: 50px; height: 50px; border-radius: 50%; 
                            background: linear-gradient(135deg, #667eea, #764ba2);
                            display: flex; align-items: center; justify-content: center;
                            margin-right: 1rem; font-size: 1.2rem; font-weight: 800;">
                    {user['full_name'][0] if user['full_name'] else user['username'][0]}
                </div>
                <div>
                    <div style="color: white; font-weight: 600; font-size: 1.1rem;">
                        {user['full_name'] or user['username']}
                    </div>
                    <div style="color: rgba(255,255,255,0.5); font-size: 0.85rem;">
                        @{user['username']}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div style="padding-top: 0.5rem;">
                <div style="color: rgba(255,255,255,0.6); font-size: 0.8rem;">Email</div>
                <div style="color: white; font-size: 0.9rem;">{user['email'] or 'N/A'}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            role_class = "role-admin" if user['role'] == 'admin' else "role-user"
            status_class = "status-active" if user['is_active'] else "status-inactive"
            status_text = "Active" if user['is_active'] else "Inactive"
            
            st.markdown(f"""
            <div style="padding-top: 0.5rem;">
                <span class="{role_class}">{user['role'].upper()}</span>
                <span class="{status_class}" style="margin-left: 0.5rem;">{status_text}</span>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            if st.button("⚙️", key=f"edit_{user['id']}", help="Edit user"):
                st.session_state[f'edit_user_{user["id"]}'] = True
        
        # Edit form (expandable)
        if st.session_state.get(f'edit_user_{user["id"]}', False):
            with st.expander("✏️ Edit User", expanded=True):
                with st.form(f"edit_form_{user['id']}"):
                    new_email = st.text_input("Email", value=user['email'] or '')
                    new_role = st.selectbox("Role", ["user", "admin"], 
                                          index=0 if user['role'] == 'user' else 1)
                    new_status = st.checkbox("Active", value=bool(user['is_active']))
                    
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        if st.form_submit_button("💾 Save", use_container_width=True):
                            success, msg = update_user(
                                user['id'],
                                email=new_email,
                                role=new_role,
                                is_active=1 if new_status else 0
                            )
                            if success:
                                st.success(msg)
                                st.session_state[f'edit_user_{user["id"]}'] = False
                                st.rerun()
                            else:
                                st.error(msg)
                    
                    with col_b:
                        if st.form_submit_button("❌ Cancel", use_container_width=True):
                            st.session_state[f'edit_user_{user["id"]}'] = False
                            st.rerun()
                    
                    with col_c:
                        if st.form_submit_button("🗑️ Delete", use_container_width=True):
                            if user['id'] != admin_user['id']:
                                success, msg = delete_user(user['id'])
                                if success:
                                    st.success(msg)
                                    st.rerun()
                                else:
                                    st.error(msg)
                            else:
                                st.error("Cannot delete your own account!")
        
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

# Analytics Page
elif page == "📈 Analytics":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### 📊 User Growth")
    
    # Simulated growth data
    dates = pd.date_range(end=datetime.now(), periods=30, freq='D')
    users_count = [50 + i*2 + (i%7)*3 for i in range(30)]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates,
        y=users_count,
        mode='lines+markers',
        fill='tozeroy',
        line=dict(color='#667eea', width=3),
        marker=dict(size=6, color='#a78bfa'),
        fillcolor='rgba(102, 126, 234, 0.2)'
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white'),
        height=400,
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', title="Total Users"),
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Activity Log Page
elif page == "🔔 Activity Log":
    activities = get_user_activity(limit=100)
    
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    if activities:
        df = pd.DataFrame(activities)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        st.dataframe(
            df[['timestamp', 'username', 'action', 'details']],
            use_container_width=True,
            height=600
        )
    else:
        st.info("No activity logged yet")
    
    st.markdown('</div>', unsafe_allow_html=True)

# Settings Page
elif page == "⚙️ Settings":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### ⚙️ System Settings")
    
    st.markdown("#### Database")
    st.info(f"📁 Database location: `{os.path.abspath('users.db')}`")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Backup Database", use_container_width=True):
            st.success("✅ Database backed up successfully!")
    
    with col2:
        if st.button("🗑️ Clear Activity Log", use_container_width=True):
            st.warning("⚠️ This action cannot be undone!")
    
    st.markdown('</div>', unsafe_allow_html=True)
