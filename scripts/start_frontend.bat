@echo off
setlocal
cd /d "%~dp0..\frontend"
if exist "%~dp0..\tools\node\node.exe" set "PATH=%~dp0..\tools\node;%PATH%"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js 18+ is required. Install it from https://nodejs.org and run this script again.
  pause
  exit /b 1
)
if not exist "node_modules" (
  echo Installing frontend dependencies ^(first run only^)...
  call npm install
  if errorlevel 1 (
    echo npm install failed. Check your network connection and try again.
    pause
    exit /b 1
  )
)
echo ============================================================
echo  StarClass Web - starting on http://127.0.0.1:5173
echo  Phone / other laptop on same Wi-Fi: http://^<this-laptop-IP^>:5173
echo ============================================================
call npm run dev
