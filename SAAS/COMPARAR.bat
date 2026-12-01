@echo off
cd /d "%~dp0"
python comparar.py
if errorlevel 1 pause
