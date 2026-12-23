@echo off
setlocal
cd /d "%~dp0.."
echo ============================================================
echo  StarClass - push main branch and all release tags to GitHub
echo  Account : https://github.com/NaidKhan
echo  Repo    : https://github.com/NaidKhan/StarClass-Smart-Learning-Platform
echo ============================================================
git remote remove origin >nul 2>nul
git remote add origin https://github.com/NaidKhan/StarClass-Smart-Learning-Platform.git
echo.
echo Pushing main and tags (you must be signed in to GitHub with push access)...
git push -u origin main --tags
if errorlevel 1 (
  echo.
  echo Push failed. Sign in with GitHub Desktop / Git Credential Manager or run:
  echo   gh auth login
  echo Then create the empty repository at https://github.com/new under NaidKhan
  echo and run this script again.
  pause
  exit /b 1
)
echo.
echo Done. Open https://github.com/NaidKhan/StarClass-Smart-Learning-Platform
endlocal
