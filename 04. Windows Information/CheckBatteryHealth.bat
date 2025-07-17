@echo off
title 🔋 Battery Health Checker (Chrome Version) - By Nikhil
color 0B

echo ======================================
echo    🔧 Battery Health Report Generator
echo         (Chrome Auto Open)
echo ======================================
echo.

:: Set output file path
set "reportPath=%USERPROFILE%\Desktop\battery-report.html"

:: Generate battery report
echo ⚙️ Generating battery report...
powercfg /batteryreport /output "%reportPath%" >nul

:: Wait for generation
timeout /t 2 >nul

:: Check if Chrome exists
set "chromePath="

:: Try common Chrome locations
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set "chromePath=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "chromePath=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"

:: If Chrome found, open report
if defined chromePath (
    echo ✅ Battery report saved at: %reportPath%
    echo 🌐 Opening in Google Chrome...
    "%chromePath%" "%reportPath%"
) else (
    echo ⚠️ Google Chrome not found!
    echo Opening with default browser instead...
    start "" "%reportPath%"
)

echo.
pause
