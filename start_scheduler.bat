@echo off
echo ========================================
echo   Glamour Touch Appointment Scheduler
echo ========================================
echo.
echo Starting scheduler in a new window...
echo This will send appointment reminders and cancellation alerts.
echo.
echo Press Ctrl+C in the scheduler window to stop it.
echo.

start "Appointment Scheduler" cmd /k "venv\Scripts\activate && python scheduler.py"

echo.
echo ✅ Scheduler started in new window!
echo 💡 Keep both windows running for full functionality:
echo    • Main server window (for web access)
echo    • Scheduler window (for email reminders)
echo.
echo Press any key to exit this window...
pause > nul
