#!/bin/bash
set -e

echo "=========================================="
echo "Security Testing Environment Setup"
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "Python version:"
python3 --version

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create logs directory
mkdir -p logs

echo "=========================================="
echo "Setup complete! Environment ready."
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo "=========================================="
