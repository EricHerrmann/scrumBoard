@echo off
setlocal

set SCRIPT_DIR=%~dp0
for %%I in ("%SCRIPT_DIR%..") do set PROJECT_ROOT=%%~fI

cd /d "%PROJECT_ROOT%"

set CHANGED=
for /f %%I in ('git status --porcelain -- Dockerfile docker-compose.yml .dockerignore backend frontend 2^>nul') do (
  set CHANGED=1
  goto :afterChangeCheck
)
:afterChangeCheck

if defined CHANGED (
  echo Detected source changes in Docker build context.
  set /p REBUILD=Rebuild image before startup? [y/N]: 
  if /I "%REBUILD%"=="y" (
    docker compose build pm-app
    if errorlevel 1 exit /b 1
  )
)

docker compose up -d
if errorlevel 1 exit /b 1

docker compose ps
if errorlevel 1 exit /b 1

echo App is running at http://localhost:8000
