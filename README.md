# Security audit and automated tests

This workspace contains a securitized version of `input.py`, an original backup, a vulnerability report, and helper scripts to reproduce and run automated checks.

Files generated:

- `input_backup.py` — exact copy of the original file before fixes (keeps the vulnerable baseline).
- `input.py` — hardening applied: removed hardcoded secrets, removed eval/pickle/subprocess-shell, added input validation, safe DB access, masked logging, and environment-driven secrets.
- `report.json` — structured vulnerability report with per-fix explanations.
- `requirements.txt` — Python dependencies (`boto3`, `requests`).
- `Dockerfile` — container image that installs dependencies and runs `auto_test.py` by default.
- `setup.sh` — create a Python virtual environment and install requirements (Linux/macOS).
- `run_test.sh` — run tests for a specified file (Linux/macOS). Usage: `./run_test.sh input.py`.
- `run_test.bat` — run tests on Windows. Usage: `run_test.bat input.py`.
- `test_runner.py` — the test harness that performs static/safe pattern checks on a target file and returns non-zero when issues are found.
- `auto_test.py` — detects environment, runs tests for `input_backup.py` and `input.py` in sequence, and writes logs to `logs/test_run.log` including a final `TEST PASSED` or `TEST FAILED` line.
- `logs/test_run.log` — created by `auto_test.py` when run.

Setup instructions

1. (Optional) Create and activate a virtual environment:

   - Linux/macOS:
     - bash: `./setup.sh`
     - Then: `source .venv/bin/activate`

   - Windows (manual):
     - `python -m venv .venv`
     - `.\.venv\Scripts\activate`
     - `pip install -r requirements.txt`

2. Install dependencies (if you didn't run `setup.sh`):

   pip install -r requirements.txt

Running the tests

- Linux/macOS:
  - `./run_test.sh input_backup.py` (expected to detect issues)
  - `./run_test.sh input.py` (expected to pass)

- Windows:
  - `run_test.bat input_backup.py`
  - `run_test.bat input.py`

Automated run

- `python auto_test.py` will detect the environment (Windows, POSIX, or Docker), run both tests in order, and append a detailed log to `logs/test_run.log`.

Interpreting the logs

- Each test entry includes a timestamp, the test output, and a per-file result line: `TEST PASSED` or `TEST FAILED`.
- The final log entry contains `Final result: TEST PASSED` when the baseline (`input_backup.py`) fails the checks and the hardened file (`input.py`) passes. Otherwise it shows `Final result: TEST FAILED`.

Notes

- Secrets must be provided via environment variables in production. For example, set `PAYMENT_TOKEN` and `AWS_S3_BUCKET` before using S3 upload or retrieving payment tokens.
- The test runner performs static pattern checks (no unsafe execution) so it is safe to run against vulnerable code.
