@echo off
rem Builds dist\PottyTimer\PottyTimer.exe
cd /d "%~dp0"
if not exist .venv py -3 -m venv .venv
.venv\Scripts\python -m pip install -q -r requirements.txt pyinstaller
.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --name PottyTimer --icon icon.ico --add-data "potty\web;potty\web" run.pyw
