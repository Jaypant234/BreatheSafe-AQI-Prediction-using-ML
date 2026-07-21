@echo off
echo ========================================
echo  Installing Dependencies
echo ========================================
echo.
echo Installing required packages...
echo.
pip install -r requirements.txt
echo.
echo ========================================
echo  Installation Complete!
echo ========================================
echo.
echo To run the app, use: RUN_APP.bat
echo Or type: streamlit run app.py
echo.
pause
