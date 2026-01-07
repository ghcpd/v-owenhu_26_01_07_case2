"""Secure utilities — safely implemented versions of functions from the original module.

Security improvements:
- No hardcoded secrets (read from environment)
- No shell=True or subprocess invocation with untrusted input
- Parameterized SQL to prevent injection
- No use of pickle for untrusted data
- Removed eval; implemented an allowlisted task dispatcher
- Network calls validated and time-limited
- Sensitive values are redacted from logs
"""
from __future__ import annotations

import os
import re
import json
import logging
import sqlite3
from typing import Any, Optional

# boto3 and requests are imported lazily inside the functions that need them

# Configure module logger
logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

# Read secrets from environment (never hardcode credentials)
S3_BUCKET = os.getenv("S3_BUCKET", "my-bucket")
PAYMENT_TOKEN_ENV = os.getenv("PAYMENT_TOKEN")
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

# Network/URL allowlist for internal data fetching
_INTERNAL_URL_ALLOWLIST = ("localhost", "127.0.0.1")

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# ---- Safe implementations ----

def upload_backup(file_path: str, bucket: Optional[str] = None) -> None:
    """Upload a file to S3 using boto3. Validates the path and uses
    application credentials (from environment/instance profile).

    Raises:
        FileNotFoundError: if file_path does not exist
        ValueError: if file_path is not a file
        RuntimeError: on upload failure
    """
    # lazy-import so module can be imported in environments without boto3
    try:
        import boto3
    except Exception as exc:  # pragma: no cover - environment issue
        raise RuntimeError("boto3 is required for upload_backup") from exc

    bucket = bucket or S3_BUCKET
    path = os.path.abspath(file_path)
    if not os.path.exists(path):
        raise FileNotFoundError(f"file not found: {file_path}")
    if not os.path.isfile(path):
        raise ValueError("path is not a regular file")

    s3 = boto3.client("s3", region_name=AWS_REGION)
    try:
        s3.upload_file(path, bucket, os.path.basename(path))
        logger.info("uploaded backup to s3://%s/%s", bucket, os.path.basename(path))
    except Exception as exc:
        logger.exception("failed to upload backup")
        raise RuntimeError("s3 upload failed") from exc


def load_user_profile(profile_path: str) -> dict:
    """Load a user profile. Only JSON is accepted to avoid arbitrary code
    execution from pickle. If you absolutely must load pickle, implement a
    signed payload and explicit allowlist.
    """
    path = os.path.abspath(profile_path)
    if not os.path.exists(path):
        raise FileNotFoundError(profile_path)

    if path.lower().endswith((".json", ".jsonl")):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    raise ValueError("unsupported profile format; only JSON is allowed")


def get_user(email: str) -> Optional[tuple]:
    """Return a user row by email using a parameterized query (prevents SQLi).
    Performs basic email validation.
    """
    if not _EMAIL_RE.match(email):
        raise ValueError("invalid email address")

    conn = sqlite3.connect("users.db")
    try:
        cur = conn.execute("SELECT * FROM users WHERE email = ?", (email,))
        return cur.fetchone()
    finally:
        conn.close()


def fetch_internal_data(url: str, *, timeout: float = 5.0) -> str:
    """Fetch data only from allowlisted internal hosts with a timeout.

    Raises ValueError for disallowed hosts.
    """
    # validate host using the standard library so tests don't require external deps
    from urllib.parse import urlparse

    parsed = urlparse(url)
    host = parsed.hostname
    if not host or host not in _INTERNAL_URL_ALLOWLIST:
        raise ValueError("disallowed host")

    # only import requests when we are actually going to perform the network call
    try:
        import requests
    except Exception as exc:  # pragma: no cover - environment issue
        raise RuntimeError("requests is required for fetch_internal_data") from exc

    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    return resp.text


# Replace eval with a safe, allowlisted command dispatcher
def _admin_status() -> str:
    return "ok"


def _admin_cleanup() -> str:
    # implement safe cleanup tasks here
    return "cleaned"


_ADMIN_TASKS = {
    "status": _admin_status,
    "cleanup": _admin_cleanup,
}


def run_admin_task(task_name: str) -> Any:
    """Run a pre-defined admin task by name. No arbitrary code execution.

    Raises KeyError if task is not allowlisted.
    """
    func = _ADMIN_TASKS.get(task_name)
    if func is None:
        raise KeyError("unknown admin task")
    return func()


def _redact(value: str) -> str:
    if not value:
        return value
    if len(value) <= 8:
        return "****"
    return value[:4] + "..." + value[-4:]


def log_error(error: Exception, token: Optional[str] = None) -> None:
    """Log an error without printing secrets.

    Tokens are redacted before emission.
    """
    redacted = _redact(token) if token else None
    logger.error("Error occurred: %s, token=%s", error, redacted)


def get_payment_token() -> str:
    """Return payment token from environment or raise if missing.
    Do not store production secrets in source code.
    """
    if not PAYMENT_TOKEN_ENV:
        raise EnvironmentError("payment token not configured")
    return PAYMENT_TOKEN_ENV


def helper() -> str:
    return "helper ok"


__all__ = [
    "upload_backup",
    "load_user_profile",
    "get_user",
    "fetch_internal_data",
    "run_admin_task",
    "log_error",
    "get_payment_token",
    "helper",
]
