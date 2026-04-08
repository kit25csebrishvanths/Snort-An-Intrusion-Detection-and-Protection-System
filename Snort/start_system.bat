@echo off
echo ==========================================
echo Starting NIDS Web Dashboard...
echo ==========================================
start "NIDS Dashboard" cmd /c "python app.py"

echo.
echo ==========================================
echo Starting Real-Time Snort Bridge...
echo ==========================================
start "Snort Capture Engine" cmd /c "python run_real_snort.py"

echo.
echo Both systems have been launched in separate windows!
echo Please go to http://127.0.0.1:5000 in your browser.
pause
