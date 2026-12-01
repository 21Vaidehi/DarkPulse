@echo off
setlocal
cd /d "%~dp0"
set "APP_DIR=%~dp0"
set "PS=%TEMP%\DarkPulseShortcut_%RANDOM%.ps1"
>"%PS%" echo $ErrorActionPreference = 'Stop'
>>"%PS%" echo $dir = '%APP_DIR:~0,-1%'
>>"%PS%" echo $shell = New-Object -ComObject WScript.Shell
>>"%PS%" echo $desktop = [Environment]::GetFolderPath('Desktop')
>>"%PS%" echo $lnk = $shell.CreateShortcut((Join-Path $desktop 'DarkPulse Personal Cyber Defense.lnk'))
>>"%PS%" echo $lnk.TargetPath = (Join-Path $dir 'START_DARKPULSE.bat')
>>"%PS%" echo $lnk.WorkingDirectory = $dir
>>"%PS%" echo $lnk.IconLocation = (Join-Path $dir 'DarkPulse_icon.ico')
>>"%PS%" echo $lnk.Description = 'Launch DarkPulse local defensive monitoring and browser protection'
>>"%PS%" echo $lnk.Save()
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PS%"
set "RC=%ERRORLEVEL%"
del "%PS%" >nul 2>&1
if "%RC%"=="0" (echo Desktop shortcut created with DarkPulse shield icon.) else (echo Could not create shortcut. You can still double-click START_DARKPULSE.bat.)
pause
exit /b %RC%
