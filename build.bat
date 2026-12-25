@echo off
rem Builds dist\KDL Potty Timer\KDL Potty Timer.exe
cd /d "%~dp0"
if not exist .venv py -3 -m venv .venv
.venv\Scripts\python -m pip install -q -r requirements.txt pyinstaller
.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --name "KDL Potty Timer" --icon icon.ico --splash splash.png --manifest app.manifest --add-data "potty\web;potty\web" run.pyw
