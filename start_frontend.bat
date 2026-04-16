@echo off
echo Starting Frontend Server...
cd /d "%~dp0frontend"
echo.
echo Frontend running at: http://localhost:8080
echo.
py -3.10 -m http.server 8080
pause
