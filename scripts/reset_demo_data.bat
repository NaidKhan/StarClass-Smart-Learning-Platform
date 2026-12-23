@echo off
setlocal
cd /d "%~dp0..\backend"
echo Resetting StarClass demo database with fresh seed data (dates relative to now)...
python -m starclass.seed --reset
if errorlevel 1 (
  echo Failed to seed the database. Make sure Python 3.11+ and backend requirements are installed.
  exit /b 1
)
echo.
echo Refresh course-material PPT decks from the seeded database (56 chapter decks)...
cd /d "%~dp0.."
python scripts\generate_course_materials.py
echo Demo data is ready.
