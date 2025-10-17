@echo off
echo ============================================
echo   HONEYPOT FIREWALL SETUP
echo ============================================
echo.
echo This will allow port 5000 through Windows Firewall
echo so other devices can connect to your honeypot.
echo.
echo Press any key to continue...
pause >nul

echo.
echo Adding firewall rule...
netsh advfirewall firewall add rule name="Honeypot Flask" dir=in action=allow protocol=TCP localport=5000

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo   SUCCESS! Firewall rule added.
    echo ============================================
    echo.
    echo Your friend's laptop should now be able to connect to:
    echo   http://192.168.1.50:5000/login
    echo.
    echo To remove this rule later, run:
    echo   netsh advfirewall firewall delete rule name="Honeypot Flask"
    echo.
) else (
    echo.
    echo ============================================
    echo   ERROR: Administrator rights required
    echo ============================================
    echo.
    echo Please RIGHT-CLICK this file and select:
    echo   "Run as administrator"
    echo.
)

echo.
pause
