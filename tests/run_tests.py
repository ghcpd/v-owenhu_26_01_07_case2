#!/usr/bin/env python3
import sys
import os
import runpy
import tempfile
import sqlite3
import pickle
import json

def run_checks(module_path):
    print(f"Running tests for {module_path}")
    is_backup = os.path.basename(module_path).startswith("input_backup")

    import subprocess

    module_file = os.path.abspath(module_path)

    with tempfile.TemporaryDirectory() as td:
        runner = os.path.join(os.path.dirname(__file__), "_subtest.py")
        proc = subprocess.Popen([sys.executable, runner, module_file, str(is_backup)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=td)
        out, _ = proc.communicate()
        print(out)
        if proc.returncode != 0:
            print(f"Subprocess tests failed for {module_path}")
            return 1
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: run_tests.py <module_path>")
        sys.exit(2)
    rc = run_checks(sys.argv[1])
    sys.exit(rc)
    
