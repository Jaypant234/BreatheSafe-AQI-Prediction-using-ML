@echo off
color 0A
title BreatheSafe - Air Quality App

echo.
echo ========================================
echo    🌍 BreatheSafe - Air Quality App
echo ========================================
echo.
echo Starting the app...
echo.
echo The app will open in your browser automatically!
echo.
echo 📱 Access URLs:
echo    Local:   http://localhost:8501
echo    Network: http://192.168.1.6:8501
echo.
echo 💡 First time?
echo    1. Click "Sign Up" to create account
echo    2. Login with your username/password
echo    3. Select your city
echo    4. Click "Check Air Quality Now"
echo.
echo ⚠️ To stop the app: Close this window
echo.
echo ========================================
echo.

streamlit run app.py

pause
