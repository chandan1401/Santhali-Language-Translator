@echo off
echo ============================================
echo    Santhali Translator - Multilingual Edition
echo    Version 2.0 - ANY Language to Santhali
echo ============================================
echo.

cd /d "%~dp0backend"

echo Starting multilingual translation server...
echo.
echo Features:
echo  - Auto language detection (200+ languages)
echo  - Pivot translation through English
echo  - Translation caching for speed
echo  - TTS support (Sarvam AI)
echo.
echo Model: NLLB-200 (600M parameters)
echo First run will download ~2.4GB model
echo.
echo Once you see "Running on http://127.0.0.1:5002"
echo Open http://localhost:8080 in your browser
echo.

py -3.10 app_multilingual.py

pause
