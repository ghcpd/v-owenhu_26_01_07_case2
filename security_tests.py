#!/usr/bin/env python3
import argparse
import importlib.util
import os
import re
import sys
import sqlite3
import pickle
import json
import time
import io
from contextlib import redirect_stdout

EXPLOIT_FILES = {
    'upload': 'exploit_upload.txt',
    'eval': 'exploit_eval.txt',
    'pickle': 'exploit_pickle.txt'
}


def find_hardcoded_secrets(file_path):
    findings = []
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    if re.search(r"AKIA[0-9A-Z]+", content):
        findings.append('AWS key pattern found')
    if re.search(r"sk_(live|test)_[0-9A-Za-z]+", content):
        findings.append('Payment token pattern found')
    return findings


def import_module_from_path(path, name='target'):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_upload_injection(mod):
    # Remove any existing exploit file
    of = EXPLOIT_FILES['upload']
    try:
        if os.path.exists(of):
            os.remove(of)
        # Craft payload that would run command if shell=True
        payload = f"dummy.txt; echo UPLOAD_EXPLOIT > {of}"
        try:
            mod.upload_backup(payload)
        except Exception:
            # Exception is okay; check whether exploit file was created
            pass
        return os.path.exists(of)
    finally:
        if os.path.exists(of):
            os.remove(of)


def test_eval_injection(mod):
    of = EXPLOIT_FILES['eval']
    try:
        if os.path.exists(of):
            os.remove(of)
        # Payload that would execute if eval is used
        payload = "__import__('os').system('echo EVAL_EXPLOIT > {}')".format(of)
        try:
            mod.run_admin_task(payload)
        except Exception:
            pass
        return os.path.exists(of)
    finally:
        if os.path.exists(of):
            os.remove(of)


def test_pickle_deserialize(mod):
    of = EXPLOIT_FILES['pickle']
    fname = 'malicious.pkl'
    class Evil(object):
        def __reduce__(self):
            return (os.system, (f"echo PICKLE_EXPLOIT > {of}",))
    # Create malicious pickle
    with open(fname, 'wb') as f:
        pickle.dump(Evil(), f)
    try:
        try:
            mod.load_user_profile(fname)
        except Exception:
            pass
        return os.path.exists(of)
    finally:
        if os.path.exists(of):
            os.remove(of)
        if os.path.exists(fname):
            os.remove(fname)


def test_sql_injection(mod):
    db = 'users.db'
    if os.path.exists(db):
        os.remove(db)
    conn = sqlite3.connect(db)
    try:
        cur = conn.cursor()
        cur.execute('CREATE TABLE users(id INTEGER PRIMARY KEY, email TEXT)')
        cur.execute('INSERT INTO users(email) VALUES (?)', ('victim@example.com',))
        conn.commit()
    finally:
        conn.close()

    try:
        res = mod.get_user("' OR '1'='1")
        return res is not None
    finally:
        if os.path.exists(db):
            os.remove(db)


def test_fetch_validation(mod):
    # Should reject localhost or private addresses explicitly
    try:
        try:
            mod.fetch_internal_data('http://localhost')
            return True  # If it returned without raising, consider it vulnerable
        except ValueError:
            return False
        except Exception:
            # Any other exception is acceptable (network), but not explicit rejection
            return True
    except Exception:
        return True


def test_log_redaction(mod):
    # Capture logging output
    buf = io.StringIO()
    token = 'SECRETTOKEN1234'
    try:
        with redirect_stdout(buf):
            try:
                mod.log_error('oops', token)
            except Exception:
                pass
        out = buf.getvalue()
        # If token appears verbatim, it's not redacted
        return token in out
    finally:
        buf.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--module', required=True, help='Path to module file to test')
    args = parser.parse_args()
    path = args.module

    vulnerabilities = []

    # Static scan for secrets
    secrets = find_hardcoded_secrets(path)
    if secrets:
        vulnerabilities.extend(secrets)

    # Dynamic import
    try:
        mod = import_module_from_path(path, name='target_mod')
    except Exception as e:
        print(json.dumps({'status': 'error', 'error': f'Failed to import module: {e}'}))
        sys.exit(2)

    # Run dynamic tests
    if test_upload_injection(mod):
        vulnerabilities.append('Command injection via upload_backup')
    if test_eval_injection(mod):
        vulnerabilities.append('Arbitrary code execution via run_admin_task')
    if test_pickle_deserialize(mod):
        vulnerabilities.append('Unsafe pickle deserialization in load_user_profile')
    if test_sql_injection(mod):
        vulnerabilities.append('SQL injection in get_user')
    if test_fetch_validation(mod):
        vulnerabilities.append('Possible SSRF: fetch_internal_data allows private hosts')
    if test_log_redaction(mod):
        vulnerabilities.append('Sensitive tokens are logged in plaintext by log_error')

    result = {
        'module': path,
        'vulnerabilities': vulnerabilities,
        'summary': {
            'count': len(vulnerabilities)
        }
    }

    print(json.dumps(result, indent=2))
    sys.exit(len(vulnerabilities))


if __name__ == '__main__':
    main()
