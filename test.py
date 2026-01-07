#!/usr/bin/env python3

import sys
import os
import subprocess
import sqlite3
import json
import tempfile

def test_sql_injection(module):
    # Create a test db
    conn = sqlite3.connect(':memory:')
    conn.execute('CREATE TABLE users (email TEXT, name TEXT)')
    conn.execute("INSERT INTO users VALUES ('test@example.com', 'Test User')")
    conn.commit()
    
    # Monkey patch the connect
    original_connect = sqlite3.connect
    sqlite3.connect = lambda db: conn
    
    try:
        result = module.get_user("' OR '1'='1")
        if result:
            return False  # Vulnerable
        else:
            return True   # Secure
    except:
        return True  # Assume secure if error
    finally:
        sqlite3.connect = original_connect

def test_pickle_deserialization(module):
    # Create a safe json file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump({'name': 'test'}, f)
        path = f.name
    
    try:
        result = module.load_user_profile(path)
        return isinstance(result, dict)  # Secure if dict
    except:
        return False
    finally:
        os.unlink(path)

def test_eval_injection(module):
    try:
        result = module.run_admin_task("1+1")
        return result != 2  # If not eval, should not execute
    except:
        return True  # Secure if raises

def test_hardcoded_secrets(module):
    # Check if secrets are hardcoded
    import inspect
    source = inspect.getsource(module)
    if 'AKIA_TEST_SECRET' in source or 'sk_test_51N123456789SECRET' in source:
        return False  # Vulnerable
    return True

def run_tests(module_name):
    try:
        module = __import__(module_name)
        sql_secure = test_sql_injection(module)
        pickle_secure = test_pickle_deserialization(module)
        eval_secure = test_eval_injection(module)
        secrets_secure = test_hardcoded_secrets(module)
        
        all_secure = sql_secure and pickle_secure and eval_secure and secrets_secure
        return all_secure
    except Exception as e:
        print(f"Error testing {module_name}: {e}")
        return False

if __name__ == '__main__':
    backup_passed = run_tests('input_backup')
    input_passed = run_tests('input')
    
    print(f"input_backup.py secure: {backup_passed}")
    print(f"input.py secure: {input_passed}")
    
    if backup_passed:
        print("ERROR: input_backup.py should be vulnerable")
        sys.exit(1)
    if not input_passed:
        print("ERROR: input.py should be secure")
        sys.exit(1)
    
    print("All tests passed")