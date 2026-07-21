"""
Step 8: Add Forecast Tab to GUI
Run: python 08_add_forecast_tab.py
"""

# This will add a 5th tab to your GUI for 24-hour forecast

forecast_tab_code = '''
# ==================== TAB 5: 24-HOUR FORECAST ====================
with tab5:
    st.subheader(f"🔮 24-Hour AQI Forecast for {selected_city}")
    
    if st.session_state['api_data'] and st.session_state['predicted_aqi']:
        
        # Add forecast button
        if st.button("📊 Generate 24-Hour Forecast", key="forecast_btn", use_container_width=True):
            with st.spinner("Generating forecast..."):
                try:
                    from future_prediction import AQIForecaster, create_forecast_chart
                    
                    # Get current data
                    data = st.session_state['api_data']
                    pollutants = data['list'][0]['components']
                    
                    # Create forecaster
                    forecaster = AQIForecaster()
                    
                    # Generate 24-hour forecast
                    forecast_df = forecaster.predict_24hour(
                        pollutants, 
                        selected_city,
                        datetime.now()
                    )
                    
                    # Store in session
                    st.session_state['forecast'] = forecast_df
                    
                    # Show forecast chart
                    fig = create_forecast_chart(forecast_df, selected_city)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Show forecast table
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Current AQI", f"{forecast_df.iloc[0]['aqi']}")
                    
                    with col2:
                        peak_hour, peak_aqi = forecaster.get_peak_hours(forecast_df)
                        st.metric("Peak Time", f"{peak_hour}", f"{peak_aqi} AQI")
                    
                    with col3:
                        best_hour, best_aqi = forecaster.get_best_hours(forecast_df)
                        st.metric("Best Time", f"{best_hour}", f"{best_aqi} AQI")
                    
                    # Show hourly forecast table
                    st.subheader("📋 Hourly Breakdown")
                    
                    # Format for display
                    display_df = forecast_df[['hour', 'aqi']].copy()
                    display_df.columns = ['Time', 'Predicted AQI']
                    
                    # Add AQI category
                    def get_category(aqi):
                        if aqi <= 50: return "Good"
                        elif aqi <= 100: return "Satisfactory"
                        elif aqi <= 150: return "Moderate"
                        elif aqi <= 200: return "Poor"
                        elif aqi <= 300: return "Very Poor"
                        else: return "Severe"
                    
                    display_df['Category'] = display_df['Predicted AQI'].apply(get_category)
                    
                    st.dataframe(display_df, use_container_width=True, hide_index=True)
                    
                    # Health advice based on forecast
                    st.subheader("💡 Forecast Advice")
                    
                    max_aqi = forecast_df['aqi'].max()
                    if max_aqi > 150:
                        st.warning(f"⚠️ Unhealthy levels expected at {peak_hour}. Plan outdoor activities accordingly.")
                    elif max_aqi > 100:
                        st.info(f"📌 Moderate levels expected. Sensitive groups should take precautions.")
                    else:
                        st.success(f"✅ Good air quality expected throughout the day.")
                    
                except Exception as e:
                    st.error(f"Forecast error: {e}")
        
        # Show existing forecast if available
        elif 'forecast' in st.session_state:
            from future_prediction import create_forecast_chart
            
            fig = create_forecast_chart(st.session_state['forecast'], selected_city)
            st.plotly_chart(fig, use_container_width=True)
            
    else:
        st.info("👈 First fetch data and get prediction from Dashboard tab!")
'''

# Read current gui_advanced.py
with open('gui_advanced.py', 'r', encoding='utf-8') as f:
    gui_code = f.read()

# Update tabs line to include 5th tab
gui_code = gui_code.replace(
    'tab1, tab2, tab3, tab4 = st.tabs(["🏠 Dashboard", "📈 Prediction", "📊 Analysis", "ℹ️ About"])',
    'tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏠 Dashboard", "📈 Prediction", "📊 Analysis", "ℹ️ About", "🔮 24H Forecast"])'
)

# Add forecast tab code before auto-refresh logic
gui_code = gui_code.replace(
    '# Auto-refresh logic',
    forecast_tab_code + '\n\n# Auto-refresh logic'
)

# Save updated GUI
with open('gui_advanced.py', 'w', encoding='utf-8') as f:
    f.write(gui_code)

print("✅ Added 24-Hour Forecast tab to GUI!")
print("✅ Created future_prediction.py")
print("\n🚀 Run 'streamlit run gui_advanced.py' to see the new forecast feature!")