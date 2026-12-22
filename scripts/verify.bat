@echo off
setlocal
echo ============================================================
echo  StarClass verification: pytest + frontend production build
echo ============================================================
cd /d "%~dp0..\backend"
python -m pytest -o addopts="" -v
if errorlevel 1 (
  echo.
  echo BACKEND TESTS FAILED.
  exit /b 1
)
cd /d "%~dp0..\frontend"
if exist "%~dp0..\tools\node\node.exe" set "PATH=%~dp0..\tools\node;%PATH%"
if not exist "node_modules" call npm install
call npm run build
if errorlevel 1 (
  echo.
  echo FRONTEND BUILD FAILED.
  exit /b 1
)
echo.
echo All automated checks passed.
