@echo off
echo ============================================
echo    Santhali Translator - Local Model
echo ============================================
echo.

cd /d "%~dp0backend"

echo Starting server with NLLB-200 model...
echo This will take 30-60 seconds to load the model.
echo.
echo Once you see "Running on http://127.0.0.1:5002"
echo Open http://localhost:8080 in your browser
echo.

py -3.10 app_local.py

pause
