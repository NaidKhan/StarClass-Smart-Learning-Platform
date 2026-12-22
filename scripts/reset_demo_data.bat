@echo off
setlocal
cd /d "%~dp0..\backend"
echo Resetting StarClass demo database with fresh seed data (dates relative to now)...
python -m starclass.seed --reset
if errorlevel 1 (
  echo Failed to seed the database. Make sure Python 3.11+ and backend requirements are installed.
  exit /b 1
)
echo Demo data is ready.
