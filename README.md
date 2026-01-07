# Project README

## Overview ✅

This workspace contains:

- `input.py` — **Hardened** version with security fixes (no hardcoded secrets, safe S3 upload, JSON profiles, parameterized SQL, SSRF protections, no eval).
- `input_backup.py` — Original, vulnerable copy (kept for testing and comparison).
- `tests/run_tests.py` — Test runner that executes a suite of checks against a given module file (used by `auto_test.py`).
- `auto_test.py` — Automatically runs tests for both `input_backup.py` and `input.py`, writes logs to `logs/test_run.log` and returns overall status.
- `run_test.sh` / `run_test.bat` — Platform-specific wrappers to run `auto_test.py`.
- `requirements.txt` — Python dependencies (`boto3`, `requests`).
- `Dockerfile` — Build environment for running the tests in a container.
- `setup.sh` — Script to create a virtual environment and install dependencies on Linux/macOS.
- `report.json` — Detailed vulnerability report including fixes and explanations.
- `logs/test_run.log` — Test execution logs (generated after running tests).

## Setup (Linux/macOS) 🔧

1. Ensure Python 3.8+ is installed.
2. Run:

```bash
./setup.sh
source .venv/bin/activate
```

3. Optionally set required environment variables, e.g. `PAYMENT_TOKEN`.

## Setup (Windows) 💡

1. Ensure Python 3.8+ is installed.
2. Create a virtual environment and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running tests 🧪

- Linux/macOS: `./run_test.sh`
- Windows: `run_test.bat`

Both will execute `auto_test.py` which runs tests for `input_backup.py` and `input.py` and logs the detailed outputs to `logs/test_run.log`.

## Using `auto_test.py` 🔁

`auto_test.py` will run `tests/run_tests.py` for each target file (`input_backup.py`, `input.py`) and append results to `logs/test_run.log` with timestamps and a final `TEST PASSED` or `TEST FAILED` line.

Check the log at `logs/test_run.log` for per-file outputs, timestamps, and the final status.

## Interpreting logs 📄

- Each run block contains Start/End timestamps, the captured output (including assertions and failures), and the exit code for each tested file.
- The final line of each run is `FINAL STATUS: TEST PASSED` or `TEST FAILED`.

## Notes and Recommendations 💡

- Keep secrets out of source control: use environment variables or a secrets manager.
- Use IAM roles for AWS access when running in cloud environments (avoid storing keys in code).
- Prefer safe serialization formats like JSON over `pickle` for untrusted inputs.
