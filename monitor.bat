@echo off
REM Real-time honeypot monitor
echo ========================================
echo Starting Honeypot Monitor
echo ========================================
echo.

cd /d "%~dp0"
python monitor.py
pause
