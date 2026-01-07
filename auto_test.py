#!/usr/bin/env python3
import os
import sys
import subprocess
from datetime import datetime

LOG_DIR = os.path.join(os.getcwd(), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")


def timestamp():
    return datetime.utcnow().isoformat() + "Z"


def run_test_for(path):
    cmd = [sys.executable, os.path.join("tests", "run_tests.py"), path]
    start = timestamp()
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out, _ = proc.communicate()
    end = timestamp()
    rc = proc.returncode
    return {
        "path": path,
        "start": start,
        "end": end,
        "returncode": rc,
        "output": out,
    }


def main():
    targets = ["input_backup.py", "input.py"]
    results = []
    for t in targets:
        res = run_test_for(t)
        results.append(res)

    all_passed = all(r["returncode"] == 0 for r in results)

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"=== TEST RUN {timestamp()} ===\n")
        for r in results:
            f.write(f"File: {r['path']}\n")
            f.write(f"Start: {r['start']}\n")
            f.write(f"End: {r['end']}\n")
            f.write("Output:\n")
            f.write(r['output'] + "\n")
            f.write(f"Exit code: {r['returncode']}\n")
            f.write("---\n")
        f.write("FINAL STATUS: " + ("TEST PASSED" if all_passed else "TEST FAILED") + "\n\n")

    print("FINAL STATUS:", "TEST PASSED" if all_passed else "TEST FAILED")
    sys.exit(0 if all_passed else 1)


if __name__ == '__main__':
    main()
