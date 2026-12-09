@echo off
rem Starts a small local web server for GapLens (built into Windows, no Python needed) and opens the browser.
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0serve.ps1"
if errorlevel 1 pause
