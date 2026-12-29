@echo off
setlocal
title Explain3D setup
cd /d "%~dp0"
set "BASE=%LOCALAPPDATA%\Explain3D"
set "PY=%BASE%\env\Scripts\python.exe"
set "UV_HTTP_TIMEOUT=900"
echo.
echo  Explain3D setup: about 900 MB will be downloaded. It runs once. Keep the internet on.
echo.
if not exist "%BASE%" mkdir "%BASE%"
set "UV=%BASE%\uv\uv.exe"
if exist "%UV%" goto haveuv
echo  [1/5] Getting the installer...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$env:UV_INSTALL_DIR='%BASE%\uv'; $env:UV_NO_MODIFY_PATH='1'; irm https://astral.sh/uv/install.ps1 | iex"
if not exist "%UV%" goto fail
:haveuv
if exist "%PY%" goto haveenv
echo  [2/5] Preparing Python 3.13 (your existing Python is not touched)...
"%UV%" venv --python 3.13 "%BASE%\env"
if errorlevel 1 goto fail
:haveenv
echo  [3/5] Blender engine, voice and ffmpeg...
set /a TRY=0
:again
set /a TRY+=1
"%UV%" pip install --python "%PY%" -r requirements.txt -c constraints.txt
if not errorlevel 1 goto check
if %TRY% LSS 3 goto again
goto fail
:check
echo  [4/5] Knowledge search, file reading and offline voice parts...
"%UV%" pip install --python "%PY%" -r requirements-extra.txt -c constraints.txt
if errorlevel 1 echo  Some extra parts are missing. The app still works with its fall-backs.
echo  [5/5] Redis and the offline voices...
"%PY%" extras.py
echo.
"%PY%" check.py
echo ok> "%BASE%\ready3.txt"
echo.
if "%~1"=="" pause
exit /b 0
:fail
echo.
echo  Setup did not finish. Check the internet and run setup.bat again.
echo  If it still fails, send Claude a screenshot of this window.
echo.
pause
exit /b 1
