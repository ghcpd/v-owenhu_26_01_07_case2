#!/usr/bin/env python3
import os
import platform
import subprocess
import shlex
import datetime
from pathlib import Path

LOG_DIR = Path('logs')
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / 'test_run.log'

def timestamp():
    return datetime.datetime.utcnow().isoformat() + 'Z'

def detect_env():
    system = platform.system().lower()
    if os.path.exists('/.dockerenv') or os.environ.get('IN_DOCKER') == '1':
        return 'docker'
    if system == 'windows':
        return 'windows'
    return 'unix'

def run_test_script(env, module_path):
    if env == 'windows':
        cmd = ['cmd', '/c', 'run_test.bat', module_path]
    else:
        cmd = ['bash', 'run_test.sh', module_path]

    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr

def log(msg):
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(msg + '\n')

def main():
    env = detect_env()
    overall_ok = True

    log(f"[{timestamp()}] Starting automated tests (env={env})")

    # Test input_backup.py first (we expect it to be vulnerable -> non-zero exit)
    for module in ['input_backup.py', 'input.py']:
        log(f"[{timestamp()}] Running tests for {module}")
        code, output = run_test_script(env, module)
        log(f"[{timestamp()}] Output for {module}:\n{output}")
        log(f"[{timestamp()}] Exit code for {module}: {code}")

        if module == 'input_backup.py':
            # expected vulnerable
            if code == 0:
                log(f"[{timestamp()}] Expected {module} to be vulnerable but tests returned clean. Marking failure.")
                overall_ok = False
            else:
                log(f"[{timestamp()}] {module} is vulnerable as expected.")
        else:
            # expected secure
            if code != 0:
                log(f"[{timestamp()}] Expected {module} to be secure but tests found vulnerabilities. Marking failure.")
                overall_ok = False
            else:
                log(f"[{timestamp()}] {module} is secure as expected.")

    final_status = 'TEST PASSED' if overall_ok else 'TEST FAILED'
    log(f"[{timestamp()}] {final_status}")
    print(final_status)
    return 0 if overall_ok else 1

if __name__ == '__main__':
    raise SystemExit(main())
