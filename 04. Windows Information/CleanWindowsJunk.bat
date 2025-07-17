@echo off
title [CLEANER] HackerHub C Drive Optimizer
color 0A
setlocal enabledelayedexpansion

echo ==========================================================
echo [*] C DRIVE DEEP CLEANER - NIKHIL OP EDITION
echo ==========================================================
echo.

:: STEP 1 - TEMP CLEANUP
echo [>] Deleting TEMP files...
del /s /f /q "%temp%\*.*" >nul 2>&1
del /s /f /q "%SystemRoot%\Temp\*.*" >nul 2>&1
rd /s /q "%temp%" >nul 2>&1
md "%temp%" >nul 2>&1
echo [+] TEMP folders cleaned

:: STEP 2 - PREFETCH
echo [>] Deleting Prefetch files...
del /s /f /q C:\Windows\Prefetch\*.* >nul 2>&1
echo [+] Prefetch folder cleaned

:: STEP 3 - WINDOWS UPDATE CACHE
echo [>] Clearing Windows Update Cache...
net stop wuauserv >nul 2>&1
del /s /f /q C:\Windows\SoftwareDistribution\Download\*.* >nul 2>&1
net start wuauserv >nul 2>&1
echo [+] Windows Update Cache cleaned

:: STEP 4 - DELIVERY OPTIMIZATION
echo [>] Deleting Delivery Optimization files...
del /s /f /q C:\Windows\SoftwareDistribution\DeliveryOptimization\*.* >nul 2>&1
echo [+] Delivery Optimization cleaned

:: STEP 5 - RECYCLE BIN
echo [>] Emptying Recycle Bin...
PowerShell -Command "Clear-RecycleBin -Force" >nul 2>&1
echo [+] Recycle Bin emptied

:: STEP 6 - COMPONENT STORE CLEAN
echo [>] Cleaning Component Store...
Dism.exe /online /Cleanup-Image /StartComponentCleanup >nul 2>&1
echo [+] DISM cleanup complete

:: STEP 7 - DISABLE HIBERNATION
echo [>] Disabling Hibernation (removing hiberfil.sys)...
powercfg -h off >nul 2>&1
echo [+] Hibernation disabled

:: STEP 8 - FLUSH DNS CACHE
echo [>] Flushing DNS cache...
ipconfig /flushdns >nul
echo [+] DNS cache flushed

:: STEP 9 - CLEAR FONT CACHE
echo [>] Stopping Font Cache Service...
net stop "Windows Font Cache Service" >nul 2>&1
del /f /s /q "%LOCALAPPDATA%\FontCache\*" >nul 2>&1
net start "Windows Font Cache Service" >nul 2>&1
echo [+] Font cache cleared

:: STEP 10 - REPAIR WMI
echo [>] Repairing WMI Repository...
winmgmt /salvagerepository >nul
winmgmt /verifyrepository >nul
echo [+] WMI Repository verified & repaired

:: DONE
echo.
echo ==========================================================
echo [+] CLEANUP & OPTIMIZATION COMPLETED SUCCESSFULLY!
echo [+] You just boosted your system like a pro 🔥
echo ==========================================================
echo.
pause
