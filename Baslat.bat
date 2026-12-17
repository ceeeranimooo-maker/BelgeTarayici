@echo off
cd /d "%~dp0"
set "PYTHON=python"
if exist "%USERPROFILE%\anaconda3\python.exe" (
 set "PYTHON=%USERPROFILE%\anaconda3\python.exe"
 set "PATH=%USERPROFILE%\anaconda3;%USERPROFILE%\anaconda3\Library\bin;%PATH%"
)
if exist ".venv\Scripts\python.exe" set "PYTHON=.venv\Scripts\python.exe"
"%PYTHON%" app.py
if errorlevel 1 pause
