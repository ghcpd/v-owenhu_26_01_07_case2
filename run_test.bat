@echo off
python auto_test.py
if %ERRORLEVEL% NEQ 0 (
  exit /b 1
) else (
  exit /b 0
)
