# Security Audit and Fixes

✅ Overview

This workspace contains the original and patched versions of `input.py`, automated security tests, environment setup scripts, and a report documenting each fix.

Files generated:

- `input_backup.py` — Original (insecure) copy of the source file.
- `input.py` — Secure, patched version.
- `security_tests.py` — Security tests that attempt to detect vulnerabilities (command injection, eval, pickle deserialization, SQLi, SSRF, logging of secrets).
- `run_test.sh` — Linux/macOS script to run `security_tests.py` against a specified module.
- `run_test.bat` — Windows script to run `security_tests.py` against a specified module.
- `auto_test.py` — Detects the environment, runs tests for both `input_backup.py` and `input.py`, and writes timestamped logs to `logs/test_run.log` with a final `TEST PASSED` or `TEST FAILED` status.
- `requirements.txt` — Python dependencies (`boto3`, `requests`).
- `Dockerfile` — Simple image to run tests in a container.
- `setup.sh` — Install dependencies in a virtual environment or system Python (Linux/macOS).
- `report.json` — Structured report of vulnerabilities and fixes.


## Setup

Linux/macOS:

1. Create a virtual environment (optional):
   python3 -m venv .venv
   source .venv/bin/activate
2. Install dependencies:
   ./setup.sh

Windows (PowerShell):

1. Create and activate venv (optional):
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
2. Install dependencies:
   pip install -r requirements.txt

Docker:

1. Build the image:
   docker build -t security-audit .
2. Run the container (interactive):
   docker run --rm -it security-audit /bin/bash


## Running Tests

Linux/macOS:

- To test a single module (e.g., `input.py`):
  ./run_test.sh input.py

Windows:

- To test a single module:
  run_test.bat input.py

Automatic test (both files):

- Run the environment-detecting runner:
  python3 auto_test.py

Logs will be written to `logs/test_run.log` with timestamps and final status lines like `TEST PASSED` or `TEST FAILED`.


## Interpreting Results

- `input_backup.py` is expected to be vulnerable; the security tests should detect vulnerabilities (non-zero exit code for `security_tests.py`).
- `input.py` is expected to be secure; `security_tests.py` should report zero vulnerabilities.
- `auto_test.py` considers the run successful only if `input_backup.py` is vulnerable and `input.py` is secure; otherwise it reports `TEST FAILED`.


## Notes and Tips

- Secrets should be set via environment variables: `AWS_ACCESS_KEY` and `PAYMENT_TOKEN`.
- Do not run these tests in untrusted or production environments since the original code may be intentionally vulnerable; the tests create small files to demonstrate exploitability but do not perform destructive operations.

