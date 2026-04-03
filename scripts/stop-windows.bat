@echo off
setlocal

set SCRIPT_DIR=%~dp0
for %%I in ("%SCRIPT_DIR%..") do set PROJECT_ROOT=%%~fI

cd /d "%PROJECT_ROOT%"

set FULL_DOWN=0
set REMOVE_IMAGES=0

:parse_args
if "%~1"=="" goto run_stop
if /I "%~1"=="--down" (
  set FULL_DOWN=1
  shift
  goto parse_args
)
if /I "%~1"=="--remove-images" (
  set FULL_DOWN=1
  set REMOVE_IMAGES=1
  shift
  goto parse_args
)
echo Unknown argument: %~1
echo Usage: scripts\stop-windows.bat [--down] [--remove-images]
exit /b 1

:run_stop
if "%FULL_DOWN%"=="1" (
  if "%REMOVE_IMAGES%"=="1" (
    docker compose down --rmi local
  ) else (
    docker compose down
  )
) else (
  docker compose stop
)
if errorlevel 1 exit /b 1

docker compose ps
