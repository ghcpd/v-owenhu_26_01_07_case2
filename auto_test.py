"""Automatic test executor

- Detects platform
- Runs the platform-specific test script for both input_backup.py and input.py
- Logs outputs with timestamps to logs/test_run.log
- Emits a final TEST PASSED / TEST FAILED per file
"""
from __future__ import annotations

import datetime
import os
import platform
import shlex
import subprocess
import sys
from typing import List, Tuple

ROOT = os.path.dirname(__file__)
LOG_DIR = os.path.join(ROOT, "logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")

TEST_SCRIPT_UNIX = os.path.join(ROOT, "run_test.sh")
TEST_SCRIPT_WIN = os.path.join(ROOT, "run_test.bat")

TARGETS = [
    os.path.join(ROOT, "input_backup.py"),
    os.path.join(ROOT, "input.py"),
]


def now() -> str:
    return datetime.datetime.utcnow().isoformat() + "Z"


def ensure_logs_dir() -> None:
    os.makedirs(LOG_DIR, exist_ok=True)


def run_cmd(cmd: List[str]) -> Tuple[int, str]:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return proc.returncode, proc.stdout


def run_test_for_target(target: str) -> Tuple[bool, str]:
    system = platform.system()
    if system == "Windows":
        script = TEST_SCRIPT_WIN
        # run the batch file via the shell to handle quoting and spaces reliably
        cmd_str = f'"{script}" "{target}"'
        proc = subprocess.run(cmd_str, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, shell=True)
        rc, out = proc.returncode, proc.stdout
        cmd_display = cmd_str
    else:
        script = TEST_SCRIPT_UNIX
        cmd = ["/bin/bash", script, target]
        rc, out = run_cmd(cmd)
        cmd_display = shlex.join(cmd)

    passed = rc == 0
    status_line = "TEST PASSED" if passed else "TEST FAILED"

    entry = (
        f"---\nTIMESTAMP: {now()}\nTARGET: {os.path.basename(target)}\nCOMMAND: {cmd_display}\nEXIT_CODE: {rc}\n\nOUTPUT:\n{out}\n{status_line}\n---\n"
    )
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)
    return passed, entry


def main() -> int:
    ensure_logs_dir()
    overall_ok = True
    summaries = []
    for t in TARGETS:
        passed, entry = run_test_for_target(t)
        summaries.append((os.path.basename(t), passed))
        overall_ok = overall_ok and passed

    # Print concise summary
    for name, ok in summaries:
        print(f"{name}: {'PASS' if ok else 'FAIL'}")

    if overall_ok:
        print("All tests succeeded")
        return 0
    print("One or more tests failed")
    return 2


if __name__ == "__main__":
    sys.exit(main())
