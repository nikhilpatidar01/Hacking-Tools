@echo off
:: System Information Genrate by NIKHIL PATIDAR
color 0A
title 🧠 HackerHub A to Z Recon Tool - by Nikhil

set "report=%USERPROFILE%\Desktop\HackerHub_System_Report.txt"
break > "%report%" 2>nul

echo -------------------------------------------- >> "%report%"
echo HackerHub A to Z System Dump - %DATE% %TIME% >> "%report%"
echo -------------------------------------------- >> "%report%"
echo. >> "%report%"

:: [1] SYSTEM INFO
echo [1] SYSTEM INFO >> "%report%"
systeminfo >> "%report%"
echo. >> "%report%"

:: [1A] SYSTEM AGE
echo [1A] SYSTEM AGE (Since Install) >> "%report%"
for /f "tokens=2,* delims=:" %%A in ('systeminfo ^| findstr /C:"Original Install Date"') do set installDate=%%B
powershell -Command ^
"$installDate = [datetime]'%installDate%'; ^
$now = Get-Date; ^
$diff = $now - $installDate; ^
$years = [math]::Floor($diff.TotalDays / 365); ^
$months = [math]::Floor(($diff.TotalDays %% 365) / 30); ^
$days = [math]::Floor(($diff.TotalDays %% 365) %% 30); ^
'Running since: {0} year(s), {1} month(s), {2} day(s)' -f $years, $months, $days" >> "%report%"
echo. >> "%report%"

:: [2] CPU INFO
echo [2] CPU INFO >> "%report%"
wmic cpu get Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed /format:list >> "%report%"
echo. >> "%report%"

:: [3] RAM INFO
echo [3] RAM INFO >> "%report%"
wmic MEMORYCHIP get BankLabel, Capacity, Speed, Manufacturer /format:list >> "%report%"
echo. >> "%report%"

:: [4] DISK INFO
echo [4] DISK INFO >> "%report%"
wmic diskdrive get Caption, Model, InterfaceType, MediaType, Size, Status /format:list >> "%report%"
echo. >> "%report%"

:: [5] PARTITION INFO
echo [5] PARTITION INFO >> "%report%"
wmic logicaldisk get Name, FileSystem, FreeSpace, Size, VolumeName >> "%report%"
echo. >> "%report%"

:: [6] GPU INFO
echo [6] GPU INFO >> "%report%"
wmic path win32_VideoController get Name, DriverVersion, AdapterRAM >> "%report%"
echo. >> "%report%"

:: [7] BIOS INFO
echo [7] BIOS INFO >> "%report%"
wmic bios get Manufacturer, SMBIOSBIOSVersion, ReleaseDate /format:list >> "%report%"
echo. >> "%report%"

:: [8] MOTHERBOARD INFO
echo [8] MOTHERBOARD INFO >> "%report%"
wmic baseboard get Product, Manufacturer, SerialNumber /format:list >> "%report%"
echo. >> "%report%"

:: [9] BATTERY INFO (if laptop)
echo [9] BATTERY INFO >> "%report%"
wmic path Win32_Battery get Name, EstimatedChargeRemaining, BatteryStatus >> "%report%"
echo. >> "%report%"

:: [10] NETWORK INFO
echo [10] NETWORK INFO >> "%report%"
ipconfig /all >> "%report%"
echo. >> "%report%"

:: [11] INSTALLED SOFTWARE
echo [11] INSTALLED SOFTWARE >> "%report%"
wmic product get Name, Version >> "%report%"
echo. >> "%report%"

:: [12] BITLOCKER STATUS
echo [12] BITLOCKER ENCRYPTION >> "%report%"
manage-bde -status >> "%report%"
echo. >> "%report%"

:: [13] STARTUP PROGRAMS
echo [13] STARTUP PROGRAMS >> "%report%"
wmic startup get Caption,Command >> "%report%"
echo. >> "%report%"

:: [14] CPU LOAD
echo [14] CPU LOAD (Current %) >> "%report%"
wmic cpu get loadpercentage >> "%report%"
echo. >> "%report%"

:: [15] ARP TABLE
echo [15] ARP TABLE (Devices on Network) >> "%report%"
arp -a >> "%report%"
echo. >> "%report%"

:: [16] SYSTEM UPTIME
echo [16] SYSTEM UPTIME >> "%report%"
net stats srv | findstr /C:"Statistics since" >> "%report%"
echo. >> "%report%"

:: [17] FIREWALL STATUS
echo [17] FIREWALL STATUS >> "%report%"
netsh advfirewall show allprofiles >> "%report%"
echo. >> "%report%"

:: [18] DNS CACHE
echo [18] DNS CACHE >> "%report%"
ipconfig /displaydns >> "%report%"
echo. >> "%report%"

echo ========================================================= >> "%report%"
echo ✅ SYSTEM REPORT GENERATED!                            >> "%report%"
echo 🔍 File saved at: %report%                             >> "%report%"
echo =========================================================

echo.
echo 🔥 Report ready boss! Check Desktop: HackerHub_System_Report.txt
echo.
pause