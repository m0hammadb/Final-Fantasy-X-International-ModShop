@echo off
REM FFX International Mod Studio v2.1.0
REM Developed by Mohammad Bashirinia
cd /d "%~dp0"
REM Optional: requires internet to install PyInstaller if not already installed.
py -3 -m pip install pyinstaller
if errorlevel 1 goto failed
py -3 -m PyInstaller --noconfirm --clean --windowed --onedir --name FFX_Mod_Studio --add-data "monsters.csv;." studio.py
if errorlevel 1 goto failed
echo Built: dist\FFX_Mod_Studio\FFX_Mod_Studio.exe
pause
exit /b 0
:failed
echo Build failed. The Python launcher still works without PyInstaller.
pause
exit /b 1
