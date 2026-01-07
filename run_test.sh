#!/bin/bash

# Security vulnerability test script for Linux/macOS
# Tests that vulnerabilities ARE in input_backup.py and ARE FIXED in input.py

echo "=========================================="
echo "Security Testing - Linux/macOS Version"
echo "=========================================="
echo ""

# ============ TESTS FOR VULNERABLE VERSION ============
echo "Testing vulnerable version: input_backup.py"
echo ""

# Test 1: Verify hardcoded AWS key exists in backup (SHOULD be there)
echo "Test 1: Verifying hardcoded AWS key in input_backup.py..."
if ! grep -q "AKIA_TEST_SECRET" input_backup.py; then
    echo "✗ FAIL: Hardcoded AWS key NOT found in input_backup.py (should be present)"
    exit 1
fi
echo "✓ PASS: Hardcoded AWS key verified in input_backup.py"

# Test 2: Verify hardcoded payment token exists in backup
echo "Test 2: Verifying hardcoded payment token in input_backup.py..."
if ! grep -q "sk_test_" input_backup.py; then
    echo "✗ FAIL: Hardcoded payment token NOT found in input_backup.py (should be present)"
    exit 1
fi
echo "✓ PASS: Hardcoded payment token verified in input_backup.py"

# Test 3: Verify shell=True exists in backup
echo "Test 3: Verifying shell=True in input_backup.py..."
if ! grep -q "shell=True" input_backup.py; then
    echo "✗ FAIL: shell=True NOT found in input_backup.py (should be present)"
    exit 1
fi
echo "✓ PASS: shell=True vulnerability verified in input_backup.py"

# Test 4: Verify pickle usage exists in backup
echo "Test 4: Verifying pickle.load in input_backup.py..."
if ! grep -q "pickle.load" input_backup.py; then
    echo "✗ FAIL: pickle.load NOT found in input_backup.py (should be present)"
    exit 1
fi
echo "✓ PASS: Insecure pickle.load verified in input_backup.py"

# Test 5: Verify SQL injection exists in backup
echo "Test 5: Verifying SQL injection in input_backup.py..."
if ! grep -q "WHERE email = '{email}'" input_backup.py; then
    echo "✗ FAIL: SQL injection NOT found in input_backup.py (should be present)"
    exit 1
fi
echo "✓ PASS: SQL injection vulnerability verified in input_backup.py"

# Test 6: Verify eval() exists in backup
echo "Test 6: Verifying eval() in input_backup.py..."
if ! grep -q "eval(" input_backup.py; then
    echo "✗ FAIL: eval() NOT found in input_backup.py (should be present)"
    exit 1
fi
echo "✓ PASS: eval() vulnerability verified in input_backup.py"

echo ""
echo "============ TESTS FOR SECURE VERSION ============"
echo "Testing secure version: input.py"
echo ""

# Test 7: Verify environment variable usage in secure version
echo "Test 7: Verifying environment variable usage in input.py..."
if ! grep -q "os.getenv" input.py; then
    echo "✗ FAIL: Environment variable usage not found in input.py"
    exit 1
fi
echo "✓ PASS: Environment variables used in input.py"

# Test 8: Verify hardcoded AWS key is removed
echo "Test 8: Verifying hardcoded AWS key is removed in input.py..."
if grep -q "AKIA_TEST_SECRET" input.py; then
    echo "✗ FAIL: Hardcoded AWS key still present in input.py"
    exit 1
fi
echo "✓ PASS: Hardcoded AWS key removed from input.py"

# Test 9: Verify hardcoded payment token is removed
echo "Test 9: Verifying hardcoded payment token is removed in input.py..."
if grep -q "sk_test_" input.py; then
    echo "✗ FAIL: Hardcoded payment token still present in input.py"
    exit 1
fi
echo "✓ PASS: Hardcoded payment token removed from input.py"

# Test 10: Verify shell=True is removed
echo "Test 10: Verifying shell=True is removed in input.py..."
if grep -q "shell=True" input.py; then
    echo "✗ FAIL: shell=True still present in input.py"
    exit 1
fi
echo "✓ PASS: shell=True removed from input.py"

# Test 11: Verify pickle is removed
echo "Test 11: Verifying pickle.load is removed in input.py..."
if grep -q "pickle.load" input.py; then
    echo "✗ FAIL: pickle.load still present in input.py"
    exit 1
fi
echo "✓ PASS: pickle.load removed from input.py"

# Test 12: Verify parameterized SQL is used
echo "Test 12: Verifying parameterized SQL in input.py..."
if ! grep -q "WHERE email = ?" input.py; then
    echo "✗ FAIL: Parameterized SQL not found in input.py"
    exit 1
fi
echo "✓ PASS: Parameterized SQL used in input.py"

# Test 13: Verify eval() is removed
echo "Test 13: Verifying eval() is removed in input.py..."
if grep -q "eval(" input.py; then
    echo "✗ FAIL: eval() still present in input.py"
    exit 1
fi
echo "✓ PASS: eval() removed from input.py"

# Test 14: Verify whitelist-based task execution is implemented
echo "Test 14: Verifying whitelist-based task execution in input.py..."
if ! grep -q "allowed_tasks" input.py; then
    echo "✗ FAIL: Whitelist-based task execution not found in input.py"
    exit 1
fi
echo "✓ PASS: Whitelist-based task execution implemented in input.py"

echo ""
echo "=========================================="
echo "All tests passed! Security fixes verified."
echo "=========================================="
exit 0
