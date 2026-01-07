#!/usr/bin/env python3
"""Simple static test runner that checks a target Python file for common unsafe patterns.

The script performs lightweight checks (no unsafe execution) and exits with code 0 when
no problematic patterns are detected, or non-zero when any vulnerabilities are found.
"""
import sys
import re
from pathlib import Path

FILE_PATTERNS = [
    ("hardcoded_aws_key", re.compile(r"AKIA[0-9A-Z]{8,}"), "High"),
    ("hardcoded_payment_token", re.compile(r"sk_test_[0-9A-Za-z_+-]{8,}"), "High"),
    ("subprocess_shell", re.compile(r"subprocess\.run\([\s\S]*shell\s*=\s*True\)"), "Critical"),
    ("pickle_load", re.compile(r"pickle\.load\("), "Critical"),
    ("eval_call", re.compile(r"\beval\s*\("), "Critical"),
    ("sql_fstring", re.compile(r"f[\"']SELECT[\s\S]*WHERE[\s\S]*email", re.IGNORECASE), "High"),
    ("print_token", re.compile(r"token=\"?\{?token\}?\"?"), "Medium"),
]



def main(target_path: str) -> int:
    p = Path(target_path)
    if not p.exists():
        print(f"Target file not found: {target_path}")
        return 2

    text = p.read_text(encoding="utf-8")

    findings = []
    for name, pattern, severity in FILE_PATTERNS:
        if pattern.search(text):
            findings.append((name, severity, pattern.pattern))

    # Additional: detect whether outbound requests are protected by ALLOW_OUTBOUND_REQUESTS
    if "requests.get(" in text and "ALLOW_OUTBOUND_REQUESTS" not in text:
        findings.append(("requests_no_allow_flag", "Medium", "requests.get without ALLOW_OUTBOUND_REQUESTS guard"))

    # Report results
    if not findings:
        print(f"[PASS] {target_path}: no unsafe patterns detected")
        return 0

    print(f"[FAIL] {target_path}: detected {len(findings)} issue(s):")
    for i, (name, severity, snippet) in enumerate(findings, start=1):
        print(f"  {i}. {name} (severity={severity}) -> pattern: {snippet}")

    # Non-zero exit to indicate the file is vulnerable
    return 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: test_runner.py <target-file>")
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
