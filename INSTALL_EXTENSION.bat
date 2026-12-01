@echo off
setlocal
cd /d "%~dp0"
echo.
echo DarkPulse Browser Extension - One-Time Setup
echo.
echo The browser security model does not allow a normal ZIP/website to silently install an unpacked extension.
echo You only need to perform this installation once.
echo.
echo Chromium extension folder:
echo %~dp0browser-extension
start "" "chrome://extensions/"
start "" "%~dp0browser-extension"
echo.
echo In Chrome/Edge/Brave: enable Developer mode, choose Load unpacked, and select the browser-extension folder.
echo After that, the extension runs in the browser background whenever the browser is running.
echo.
pause
