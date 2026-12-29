@echo off
setlocal
title Explain3D
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Explain3D\env\Scripts\python.exe"
if exist "%PY%" if exist "%LOCALAPPDATA%\Explain3D\ready3.txt" goto run
call "%~dp0setup.bat" auto
if errorlevel 1 exit /b 1
:run
"%PY%" server.py %1
if "%ERRORLEVEL%"=="3" goto again
echo.
echo  Explain3D has stopped. If there is an error above, send Claude a screenshot.
pause
exit /b 0
:again
"%PY%" server.py --no-browser
if "%ERRORLEVEL%"=="3" goto again
pause
