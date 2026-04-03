@echo off
setlocal

set SCRIPT_DIR=%~dp0
for %%I in ("%SCRIPT_DIR%..") do set PROJECT_ROOT=%%~fI

cd /d "%PROJECT_ROOT%"

docker compose build pm-app
if errorlevel 1 exit /b 1

docker compose up -d
if errorlevel 1 exit /b 1

docker compose ps
if errorlevel 1 exit /b 1

echo Rebuilt image and started app at http://localhost:8000
