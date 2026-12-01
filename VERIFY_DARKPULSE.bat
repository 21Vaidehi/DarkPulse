@echo off
setlocal
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" (
  echo DarkPulse virtual environment not found. Run START_DARKPULSE.bat first.
  pause
  exit /b 1
)
"%PY%" "%~dp0backend\verify_install.py"
set "RC=%ERRORLEVEL%"
echo.
if "%RC%"=="0" (echo All verification checks passed.) else (echo One or more checks failed. Copy the output and send it for diagnosis.)
pause
exit /b %RC%
