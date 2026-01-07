#!/usr/bin/env python3
"""Automatically detect environment, run tests for input_backup.py and input.py, and save logs.

The script chooses the appropriate test command for the platform and writes a timestamped
log to logs/test_run.log including an overall TEST PASSED / TEST FAILED final line.
"""
import os
import sys
import subprocess
from datetime import datetime

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")

os.makedirs(LOG_DIR, exist_ok=True)


def timestamp():
    return datetime.utcnow().isoformat() + "Z"


def detect_runner():
    # Windows -> use run_test.bat
    if os.name == "nt":
        return ["cmd", "/c", "run_test.bat"]

    # Docker detection: /.dockerenv or cgroup content
    try:
        if os.path.exists("/.dockerenv"):
            return ["bash", "run_test.sh"]
        with open("/proc/1/cgroup", "r") as fh:
            if "docker" in fh.read():
                return ["bash", "run_test.sh"]
    except Exception:
        pass

    # Default to POSIX shell
    return ["bash", "run_test.sh"]


def run_test_for_file(runner_cmd, target_file):
    cmd = list(runner_cmd) + [target_file]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return proc.returncode, proc.stdout


def main():
    runner = detect_runner()

    entries = []
    for target in ("input_backup.py", "input.py"):
        rc, out = run_test_for_file(runner, target)
        status = "TEST PASSED" if rc == 0 else "TEST FAILED"
        entries.append({"file": target, "rc": rc, "output": out, "status": status, "time": timestamp()})

    # Determine overall success: backup should fail (vulnerable) and fixed should pass
    backup_ok = entries[0]["rc"] != 0
    fixed_ok = entries[1]["rc"] == 0
    overall = backup_ok and fixed_ok

    with open(LOG_FILE, "a", encoding="utf-8") as fh:
        fh.write(f"{timestamp()} - Auto test started\n")
        for e in entries:
            fh.write("---\n")
            fh.write(f"{e['time']} - File: {e['file']}\n")
            fh.write(e['output'] + "\n")
            fh.write(f"Result: {e['status']} (rc={e['rc']})\n")
        fh.write("---\n")
        final_line = "TEST PASSED" if overall else "TEST FAILED"
        fh.write(f"{timestamp()} - Final result: {final_line}\n")

    print("Logs written to:", LOG_FILE)
    print("Final result:", "PASS" if overall else "FAIL")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
