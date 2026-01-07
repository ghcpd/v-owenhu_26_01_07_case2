@echo off
REM Security vulnerability test script for Windows

echo.
echo ==========================================
echo Security Testing - Windows Version  
echo ==========================================
echo.

setlocal enabledelayedexpansion
set test_count=0
set pass_count=0

REM Helper function to count passes
REM Test 1
echo Test 1: Checking for hardcoded AWS key in input_backup.py...
find "AKIA_TEST_SECRET" input_backup.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 2
echo Test 2: Checking for hardcoded payment token in input_backup.py...
find "sk_test_" input_backup.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 3
echo Test 3: Checking for shell=True in input_backup.py...
find "shell=True" input_backup.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 4
echo Test 4: Checking for pickle.load in input_backup.py...
find "pickle.load" input_backup.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 5
echo Test 5: Checking for SQL injection in input_backup.py...
find "WHERE email = '{email}'" input_backup.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 6
echo Test 6: Checking for eval( in input_backup.py...
find "eval(" input_backup.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

echo.
echo Testing input.py secure version...
echo.

REM Test 7
echo Test 7: Checking for os.getenv in input.py...
find "os.getenv" input.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 8
echo Test 8: Checking hardcoded AWS key removed from input.py...
find "AKIA_TEST_SECRET" input.py >nul 2>&1
if errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 9
echo Test 9: Checking hardcoded payment token removed from input.py...
find "sk_test_" input.py >nul 2>&1
if errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 10
echo Test 10: Checking shell=True removed from input.py...
find "shell=True" input.py >nul 2>&1
if errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 11
echo Test 11: Checking pickle removed from input.py...
find "pickle.load" input.py >nul 2>&1
if errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 12
echo Test 12: Checking parameterized SQL in input.py...
find "WHERE email = ?" input.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 13
echo Test 13: Checking eval removed from input.py...
find "eval(" input.py >nul 2>&1
if errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

REM Test 14
echo Test 14: Checking whitelist-based task execution in input.py...
find "allowed_tasks" input.py >nul 2>&1
if not errorlevel 1 (
    echo ✓ PASS
    set /a pass_count+=1
) else (
    echo ✗ FAIL
)
set /a test_count+=1

echo.
echo ==========================================
echo Results: !pass_count!/!test_count! tests passed
echo ==========================================

if !pass_count! equ !test_count! (
    exit /b 0
) else (
    exit /b 1
)
