@echo off
echo ================================================
echo    AI Hype Tracker - Starting Services
echo ================================================

:: Start Flask backend
echo [1/2] Starting Flask API server...
start "AI Hype API" cmd /k "cd /d %~dp0 && python api/server.py"

:: Wait a bit for backend to start
timeout /t 3 /nobreak > nul

:: Start frontend
echo [2/2] Starting React frontend...
start "AI Hype Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ================================================
echo    Services Starting!
echo ================================================
echo.
echo    Frontend: http://localhost:3000
echo    Backend:  http://localhost:5000
echo.
echo    Press any key to exit this launcher...
pause > nul
