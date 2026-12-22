@echo off
setlocal
cd /d "%~dp0..\backend"
if not exist "instance" mkdir "instance"
echo ============================================================
echo  StarClass API - starting on http://127.0.0.1:5050
echo  Swagger UI: http://127.0.0.1:5050/api/docs/
echo ============================================================
python run.py
