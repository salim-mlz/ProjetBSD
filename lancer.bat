@echo off
cd /d "%~dp0"
py lancer.py 2>nul || python lancer.py
if errorlevel 1 pause
