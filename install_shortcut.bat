@echo off
REM Quick installer - Right-click and "Run as Administrator" if needed
echo.
echo Creating desktop shortcut for Santhali Translator...
echo.

powershell -ExecutionPolicy Bypass -File "%~dp0create_shortcut.ps1"

echo.
echo Press any key to exit...
pause > nul
