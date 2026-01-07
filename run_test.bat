@echo off
set MODULE=%1
if "%MODULE%"=="" set MODULE=input.py
python security_tests.py --module "%MODULE%"
exit /b %errorlevel%
