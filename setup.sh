#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv
# Activate the venv for this script's pip install step
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Environment setup complete. Activate with: source .venv/bin/activate"
