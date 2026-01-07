# Security Audit and Fix for input.py

This repository contains the audited and secured version of `input.py`, along with tools for testing and environment setup.

## Generated Files

- `input.py`: The secured version of the original code.
- `input_backup.py`: Backup of the original vulnerable code.
- `report.json`: Detailed JSON report of vulnerabilities found and fixes applied.
- `requirements.txt`: Python dependencies.
- `Dockerfile`: For containerized environment.
- `setup.sh`: Setup script for Linux/macOS.
- `run_test.sh`: Test script for Linux/macOS.
- `run_test.bat`: Test script for Windows.
- `auto_test.py`: Automated test runner that detects environment and runs tests.
- `test.py`: The actual test logic.
- `logs/test_run.log`: Log file for test runs.

## Setup Instructions

### Linux/macOS
1. Run `./setup.sh` to install dependencies.
2. Set environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `PAYMENT_TOKEN`.

### Windows
1. Install Python and pip.
2. Run `pip install -r requirements.txt`.
3. Set environment variables as above.

### Docker
1. Build: `docker build -t security-test .`
2. Run: `docker run security-test`

## Running Tests

### Manual
- Linux/macOS: `./run_test.sh`
- Windows: `run_test.bat`

### Automatic
Run `python auto_test.py` to automatically detect the environment and execute the appropriate test script. It will log all output to `logs/test_run.log` with timestamps.

## Interpreting Logs

Check `logs/test_run.log` for detailed output. The final line will be either:
- `TEST PASSED`: All security fixes are working correctly.
- `TEST FAILED`: Issues detected.

The tests verify that `input_backup.py` remains vulnerable while `input.py` is secure.