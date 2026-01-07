@echo off
setlocal enabledelayedexpansion

if "%1"=="" (
  set FILE=input.py
) else (
  set FILE=%1
)

if not exist "%FILE%" (
  echo Test target '%FILE%' not found
  exit /b 2
)

python -u test_runner.py "%FILE%"
