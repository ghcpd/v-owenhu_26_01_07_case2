#!/usr/bin/env bash
set -euo pipefail

FILE=${1:-input.py}

if [ ! -f "$FILE" ]; then
  echo "Test target '$FILE' not found"
  exit 2
fi

python -u test_runner.py "$FILE"
