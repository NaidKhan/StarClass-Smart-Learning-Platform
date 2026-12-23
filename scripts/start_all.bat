@echo off
setlocal
cd /d "%~dp0..\backend"

if /I "%~1"=="--fresh" (
  call "%~dp0reset_demo_data.bat"
) else (
  if not exist "instance\starclass.db" call "%~dp0reset_demo_data.bat"
)

echo Starting StarClass API and Web in separate windows...
start "StarClass API (5050)" /D "%~dp0..\backend" cmd /k python run.py
start "StarClass Web (5173)" /D "%~dp0..\frontend" cmd /k call "%~dp0start_frontend.bat"
timeout /t 5 /nobreak >nul
start "" "http://127.0.0.1:5173"
echo.
echo StarClass is starting:
echo   Web app ..... http://127.0.0.1:5173
echo   API ......... http://127.0.0.1:5050
echo   Swagger UI .. http://127.0.0.1:5050/api/docs/
echo.
echo Demo logins: student@starclass.edu / Student@123
echo              teacher@starclass.edu / Teacher@123
echo              alex.morgan@starclass.edu / Teacher@123   (new teacher: CS305 + DB230)
echo              admin@starclass.edu   / Admin@12345
echo Phone/laptop on the same Wi-Fi: open http://^<this-laptop-IP^>:5173  (run ipconfig to find the IPv4)
echo Tip: run "scripts\reset_demo_data.bat" before your defense to refresh exam/live dates.
endlocal
