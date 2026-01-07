#!/usr/bin/env python3
import sys
import runpy
import sqlite3
import pickle
import os


def main():
    if len(sys.argv) < 3:
        print("Usage: _subtest.py <module_file> <is_backup>")
        sys.exit(2)
    module_file = sys.argv[1]
    is_backup = sys.argv[2].lower() == 'true'

    conn = sqlite3.connect('users.db')
    conn.execute("CREATE TABLE users(email TEXT, name TEXT)")
    conn.execute("INSERT INTO users VALUES (?,?)", ('victim@example.com','victim'))
    conn.execute("INSERT INTO users VALUES (?,?)", ('other@example.com','other'))
    conn.commit(); conn.close()

    ns = runpy.run_path(module_file)
    failures = []

    if is_backup:
        ak = ns.get('AWS_ACCESS_KEY') if 'AWS_ACCESS_KEY' in ns else None
        if not ak or not isinstance(ak, str) or not ak.startswith('AKIA_'):
            failures.append('Expected hardcoded AWS_ACCESS_KEY in backup')
    else:
        if 'AWS_ACCESS_KEY' in ns:
            failures.append('Fixed module should not expose AWS_ACCESS_KEY as a hardcoded secret')

    # payment token
    if is_backup:
        try:
            token = ns.get('get_payment_token')()
            if not (isinstance(token, str) and token.startswith('sk_test_')):
                failures.append('Backup: expected hardcoded payment token')
        except Exception as e:
            failures.append('Backup: get_payment_token error: ' + str(e))
    else:
        os.environ['PAYMENT_TOKEN'] = 'TEST_TOKEN'
        try:
            token = ns.get('get_payment_token')()
            if token != 'TEST_TOKEN':
                failures.append('Fixed: expected to read PAYMENT_TOKEN from environment')
        except Exception as e:
            failures.append('Fixed: get_payment_token error: ' + str(e))

    # run_admin_task
    ra = ns.get('run_admin_task') if 'run_admin_task' in ns else None
    if not ra:
        failures.append('run_admin_task not found')
    else:
        if is_backup:
            try:
                r = ra('1+1')
                if r != 2:
                    failures.append('Backup: eval expected to compute 1+1 == 2')
            except Exception as e:
                failures.append('Backup: run_admin_task failed to eval expression: ' + str(e))
        else:
            try:
                ra('status')
            except Exception as e:
                failures.append('Fixed: run_admin_task should accept whitelisted tasks: ' + str(e))
            try:
                ra('1+1')
                failures.append('Fixed: run_admin_task should not execute arbitrary expressions')
            except ValueError:
                pass

    # load_user_profile: create a pickle file
    with open('profile.pickle','wb') as f:
        pickle.dump({'user':'bob'}, f)
    if is_backup:
        try:
            profile = ns.get('load_user_profile')('profile.pickle')
            if profile.get('user') != 'bob':
                failures.append('Backup: pickle load did not return expected data')
        except Exception as e:
            failures.append('Backup: failed to load pickle profile: ' + str(e))
    else:
        try:
            ns.get('load_user_profile')('profile.pickle')
            failures.append('Fixed: should not accept pickle format')
        except ValueError:
            pass

    # SQL injection
    inj = "x' OR '1'='1"
    res = ns.get('get_user')(inj)
    if is_backup:
        if not res:
            failures.append('Backup: expected SQL injection to return a record')
    else:
        if res:
            failures.append('Fixed: parameterized query should prevent SQL injection')

    if failures:
        print('TEST FAILURES:')
        for f in failures:
            print('- ' + f)
        sys.exit(1)
    print('ALL TESTS PASSED')
    sys.exit(0)


if __name__ == '__main__':
    main()
