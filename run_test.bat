@echo off

echo Running security tests...

python test.py

if %errorlevel% equ 0 (
    echo TEST PASSED
) else (
    echo TEST FAILED
)