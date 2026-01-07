#!/usr/bin/env bash
set -euo pipefail
MODULE=${1:-input.py}
python3 security_tests.py --module "$MODULE"
exit $?
