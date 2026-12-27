@echo off
cd /d "%~dp0"
if not exist "sofaos-live-x86_64.iso" (
  echo Place the SofaOS live ISO beside this file before starting.
  pause
  exit /b 1
)
wsl.exe -d Ubuntu --exec bash ./os/run-live.sh
if errorlevel 1 pause
