"""Lightweight security checks for input.py variants.

Behavior:
- For input_backup.py: pass if vulnerabilities are detected (demonstrates vulnerable baseline).
- For input.py: pass if no vulnerabilities are detected and basic safe behaviors hold.

This runner intentionally avoids network or cloud calls.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
import traceback
from typing import List, Tuple

VULN_PATTERNS = [
    (re.compile(r"AWS_ACCESS_KEY|AKIA[0-9A-Z]{8,}"), "Hardcoded AWS key"),
    (re.compile(r"sk_test_[A-Za-z0-9_]+"), "Hardcoded payment key"),
    (re.compile(r"subprocess\.run\([^)]*shell\s*=\s*True"), "Shell=True subprocess call"),
    (re.compile(r"pickle\.load|pickle\.loads"), "Unrestricted pickle load"),
    (re.compile(r"\beval\s*\("), "Use of eval()"),
    # Detect **unsafe** SQL constructions (f-strings, concatenation, %-formatting) but
    # avoid flagging parameterized queries that use placeholders (e.g. "WHERE email = ?").
    (re.compile(r"f[\"'].*WHERE.*email.*\{[^}]+\}.*[\"']", re.IGNORECASE), "Possible SQL injection via f-string"),
    (re.compile(r"WHERE[^\n]*\+\s*[^\n]*email", re.IGNORECASE), "Possible SQL concatenation"),
    (re.compile(r"WHERE[^\n]*%\s*\(", re.IGNORECASE), "Possible SQL %-formatting"),
    (re.compile(r"requests\.get\([^,\)]*\)"), "requests.get() call (check for timeouts/allowlist)"),
]


def read_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def find_vulns(source: str) -> List[Tuple[int, str, str]]:
    results = []
    lines = source.splitlines()
    for i, line in enumerate(lines, start=1):
        for pat, desc in VULN_PATTERNS:
            if pat.search(line):
                results.append((i, desc, line.strip()))
    return results


def import_module_from_path(path: str):
    name = os.path.splitext(os.path.basename(path))[0]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError("cannot load module")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_functional_checks(path: str, mod) -> List[str]:
    errors = []
    try:
        if not hasattr(mod, "helper"):
            errors.append("missing helper()")
        else:
            if mod.helper() != "helper ok":
                errors.append("helper() returned unexpected value")

        # For the secured module, check some safe behaviors
        if hasattr(mod, "get_user"):
            try:
                mod.get_user("not-an-email")
                errors.append("get_user should reject invalid emails")
            except ValueError:
                pass

        if hasattr(mod, "run_admin_task"):
            try:
                mod.run_admin_task("__import__('os').system('echo x')")
                errors.append("run_admin_task must not execute arbitrary code")
            except KeyError:
                pass
            except Exception:
                # any exception is acceptable as long as it didn't execute
                pass

        if hasattr(mod, "fetch_internal_data"):
            try:
                mod.fetch_internal_data("http://example.com")
                errors.append("fetch_internal_data must reject disallowed hosts")
            except ValueError:
                pass

        if hasattr(mod, "load_user_profile"):
            try:
                mod.load_user_profile(__file__)  # non-json -> should raise
                errors.append("load_user_profile should reject non-JSON formats")
            except ValueError:
                pass

    except Exception as exc:
        errors.append(f"functional check raised: {exc}")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="path to module to test")
    args = ap.parse_args()
    path = os.path.abspath(args.file)
    if not os.path.exists(path):
        print(json.dumps({"error": "file not found", "path": path}))
        return 2

    src = read_file(path)
    vulns = find_vulns(src)

    try:
        mod = import_module_from_path(path)
    except Exception:
        mod = None
        import_err = traceback.format_exc()
    else:
        import_err = None

    func_errors = []
    if mod is not None:
        func_errors = run_functional_checks(path, mod)

    report = {
        "path": path,
        "vulnerabilities_found": len(vulns),
        "vuln_details": [
            {"line": l, "desc": d, "snippet": s} for (l, d, s) in vulns
        ],
        "import_error": import_err,
        "functional_errors": func_errors,
    }

    print(json.dumps(report, indent=2))

    # Determine expectation: backup should be vulnerable; fixed should be clean
    base = os.path.basename(path)
    if base == "input_backup.py":
        # expect vulnerabilities
        if report["vulnerabilities_found"] >= 1:
            print("EXPECTED: vulnerable (baseline) — test PASSED")
            return 0
        else:
            print("EXPECTED: vulnerable (baseline) — but no vulns found — test FAILED")
            return 3
    elif base == "input.py":
        # expect no vulnerabilities and no functional errors
        if report["vulnerabilities_found"] == 0 and not report["functional_errors"]:
            print("EXPECTED: secure — test PASSED")
            return 0
        print("EXPECTED: secure — test FAILED")
        return 4
    else:
        # For unknown files, return non-zero if any vuln found
        return 0 if report["vulnerabilities_found"] == 0 else 5


if __name__ == "__main__":
    sys.exit(main())
