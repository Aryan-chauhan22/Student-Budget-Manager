@echo off
cd /d "%~dp0"
py main.py
if errorlevel 1 (
  echo.
  echo Could not launch with the Windows py launcher.
  echo Try: python main.py
  pause
)
