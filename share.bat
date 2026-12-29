@echo off
setlocal
title Explain3D for guests
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Explain3D\env\Scripts\python.exe"
if not exist "%PY%" echo  Please start start.bat once first. & pause & exit /b 1
where cloudflared >nul 2>nul && goto run
if exist "%ProgramFiles(x86)%\cloudflared\cloudflared.exe" goto run
if exist "%ProgramFiles%\cloudflared\cloudflared.exe" goto run
if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\cloudflared.exe" goto run
echo.
echo  One free program from Cloudflare is needed: cloudflared. It makes the public link.
choice /c YN /m " Install it now"
if errorlevel 2 exit /b 0
winget install --id Cloudflare.cloudflared -e --source winget
:run
"%PY%" -W ignore share.py %1
echo.
echo  Sharing has stopped.
pause
