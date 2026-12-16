@echo off
REM FFX International Mod Studio v2.1.0
REM Developed by Mohammad Bashirinia
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 studio.py
  if errorlevel 1 pause
  exit /b
)
where python >nul 2>nul
if not errorlevel 1 (
  python studio.py
  if errorlevel 1 pause
  exit /b
)
echo Python 3.10 or later with Tkinter is required. Install from https://www.python.org/downloads/windows/
pause
