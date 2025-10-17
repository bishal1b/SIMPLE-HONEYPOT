@echo off
REM Simple Honeypot Startup Script
echo ========================================
echo Starting Simple Honeypot Server
echo ========================================
echo.

cd /d "%~dp0"
python app\honeypot.py
