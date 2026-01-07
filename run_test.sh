#!/bin/bash

echo "Running security tests..."

python test.py

if [ $? -eq 0 ]; then
    echo "TEST PASSED"
else
    echo "TEST FAILED"
fi