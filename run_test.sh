#!/usr/bin/env bash
# Run security checks for a target file (Linux/macOS)
set -euo pipefail
TARGET=${1:-input.py}
python -u tests/run_checks.py "$TARGET"
EXIT_CODE=$?
exit $EXIT_CODE