@echo off
REM Run security checks for a target file (Windows)
REM Handles quoted paths and spaces robustly
setlocal
set "TARGET=%~1"
if "%TARGET%"=="" set "TARGET=input.py"
python -u "%~dp0tests\run_checks.py" "%TARGET%"
exit /b %errorlevel%