@echo off
chcp 65001 >nul
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0iniciar_archive_ai_local.ps1"
if errorlevel 1 (
  echo.
  echo El iniciador no pudo completar la ejecucion.
  pause
)
