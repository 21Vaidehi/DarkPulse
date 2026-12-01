@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title DarkPulse - One Click Launcher
set "APP_DIR=%~dp0"
set "BACKEND=%APP_DIR%backend"
set "VENV=%APP_DIR%.venv"
set "PY=%VENV%\Scripts\python.exe"
set "LOG=%APP_DIR%darkpulse_launcher.log"
set "URL=http://127.0.0.1:5000"
set "EXPECTED_BUILD=2026-10-11-personal-security-v1"

>"%LOG%" echo DarkPulse launcher started: %DATE% %TIME%
echo.
echo  DARKPULSE - LOCAL DEFENSIVE MONITORING
echo  --------------------------------------
if not exist "%BACKEND%\app.py" (
  echo ERROR: backend\app.py not found. Extract ALL files from the ZIP first.
  echo Expected backend: "%BACKEND%\app.py"
  pause
  exit /b 1
)

REM Find Python Launcher first, then ordinary Python on PATH.
where py.exe >nul 2>&1
if not errorlevel 1 (
  set "PY_BOOT=py -3"
) else (
  where python.exe >nul 2>&1
  if errorlevel 1 (
    echo ERROR: Python was not found.
    echo Install Python 3.11 or newer from python.org and enable Add Python to PATH.
    echo Then double-click START_DARKPULSE.bat again.
    pause
    exit /b 1
  )
  set "PY_BOOT=python"
)

if not exist "%PY%" (
  echo [1/4] Creating the local Python environment...
  if "%PY_BOOT%"=="py -3" (
    py -3 -m venv "%VENV%" >> "%LOG%" 2>&1
  ) else (
    python -m venv "%VENV%" >> "%LOG%" 2>&1
  )
  if errorlevel 1 (
    echo ERROR: Could not create the Python environment. See darkpulse_launcher.log.
    start "" notepad.exe "%LOG%"
    pause
    exit /b 1
  )
)
if not exist "%PY%" (
  echo ERROR: Python environment is missing after setup. See darkpulse_launcher.log.
  start "" notepad.exe "%LOG%"
  pause
  exit /b 1
)

"%PY%" -c "import flask, flask_cors, psutil" >> "%LOG%" 2>&1
if errorlevel 1 (
  echo [2/4] Installing required packages. Internet may be needed on first launch...
  "%PY%" -m pip install --upgrade pip >> "%LOG%" 2>&1
  if errorlevel 1 goto DEPENDENCY_ERROR
  "%PY%" -m pip install -r "%BACKEND%\requirements.txt" >> "%LOG%" 2>&1
  if errorlevel 1 goto DEPENDENCY_ERROR
)

REM Stop only older DarkPulse backend processes, never unrelated Python programs.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%APP_DIR%STOP_OLD_DARKPULSE.ps1" >> "%LOG%" 2>&1

REM Start backend in its own command process and redirect Python output to the log.
echo [3/4] Starting backend and checking readiness...
start "DarkPulse Backend" /min cmd.exe /d /c ""%PY%" "%BACKEND%\app.py" >> "%LOG%" 2>&1"

set /a ATTEMPTS=0
:WAIT_API
powershell.exe -NoProfile -Command "try { $r=Invoke-WebRequest -UseBasicParsing -Uri '%URL%/api/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto VERIFY_API
set /a ATTEMPTS+=1
if %ATTEMPTS% GEQ 35 goto API_TIMEOUT
timeout /t 1 /nobreak >nul
goto WAIT_API

:VERIFY_API
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $h=Invoke-RestMethod -Uri '%URL%/api/health' -TimeoutSec 3; if ($h.build_id -ne '%EXPECTED_BUILD%') { Write-Error ('Port 5000 is serving a different build: ' + $h.build_id); exit 9 }" >> "%LOG%" 2>&1
if errorlevel 1 (
  echo ERROR: Port 5000 is serving a different DarkPulse build.
  echo The app was not opened to avoid showing an old version. See darkpulse_launcher.log.
  start "" notepad.exe "%LOG%"
  pause
  exit /b 1
)

echo [4/4] Backend is ready. Opening the DarkPulse desktop application...
start "DarkPulse Desktop App" "%PY%" "%APP_DIR%native_app.py"
echo.
echo DarkPulse desktop app is running. Keep this window open while using the app.
echo To stop it, double-click STOP_DARKPULSE.bat.
pause
exit /b 0

:DEPENDENCY_ERROR
echo ERROR: Required packages could not be installed.
echo Check internet access and review darkpulse_launcher.log.
start "" notepad.exe "%LOG%"
pause
exit /b 1

:API_TIMEOUT
echo ERROR: Backend did not start within 35 seconds.
echo The exact Python error should be in darkpulse_launcher.log.
start "" notepad.exe "%LOG%"
pause
exit /b 1
