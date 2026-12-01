@echo off
setlocal
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if exist "%PY%" "%PY%" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/health', timeout=1).read()" >nul 2>&1
REM Stop only the Python process whose command line contains this DarkPulse backend path.
wmic process where "name='python.exe'" get ProcessId,CommandLine /format:list 2>nul | findstr /i "backend\\app.py" > "%TEMP%\darkpulse_processes.txt"
for /f "tokens=2 delims==" %%P in ('findstr /i "ProcessId=" "%TEMP%\darkpulse_processes.txt"') do taskkill /F /PID %%P >nul 2>&1
wmic process where "name='pythonw.exe'" get ProcessId,CommandLine /format:list 2>nul | findstr /i "backend\\app.py" > "%TEMP%\darkpulse_processes.txt"
for /f "tokens=2 delims==" %%P in ('findstr /i "ProcessId=" "%TEMP%\darkpulse_processes.txt"') do taskkill /F /PID %%P >nul 2>&1
del "%TEMP%\darkpulse_processes.txt" >nul 2>&1
echo DarkPulse backend stop requested.
timeout /t 2 /nobreak >nul
