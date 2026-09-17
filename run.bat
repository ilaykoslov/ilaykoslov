@echo off
echo Starting BOTU Trading System...
echo.

REM Start Dashboard in background
start "BOTU Dashboard" cmd /k "cd /d %~dp0 && python dashboard/app.py"

REM Wait a moment for dashboard to start
timeout /t 2 /nobreak >nul

REM Start Bot
start "BOTU Bot" cmd /k "cd /d %~dp0 && python bot/main.py"

echo.
echo BOTU System Started!
echo - Dashboard: http://localhost:8050
echo - Check the two new command windows for logs
echo.
pause
