@echo off
echo ========================================
echo Santhali Translator - Startup Script
echo ========================================
echo.

REM Check if .env exists
if not exist "backend\.env" (
    echo Creating .env file from template...
    copy "backend\.env.example" "backend\.env"
    echo Please edit backend\.env and add your API keys!
    echo.
)

REM Start backend
echo Starting backend server on port 5002...
cd backend
start cmd /k "py -3.10 app.py"

REM Wait a moment
timeout /t 2 /nobreak > nul

REM Start frontend
echo Starting frontend on port 8080...
cd ..\frontend
start cmd /k "py -3.10 -m http.server 8080"

echo.
echo ========================================
echo Servers starting...
echo Backend: http://localhost:5002
echo Frontend: http://localhost:8080
echo ========================================
echo.
echo Opening browser...
timeout /t 3 /nobreak > nul
start http://localhost:8080

echo Done! Press any key to exit this window.
pause > nul
