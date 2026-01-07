import os
import sqlite3
import json
import logging
import socket
import ipaddress
from urllib.parse import urlparse

try:
    import boto3
    _HAS_BOTO3 = True
except Exception:
    _HAS_BOTO3 = False

import requests

# Configure module logger
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# AWS S3 bucket must be provided via environment variable; do not hardcode credentials in code
# Example: export AWS_S3_BUCKET=my-bucket

def upload_backup(file_path: str) -> str:
    """Upload a local file to S3 using boto3 when available and configured.

    The function is safe to run in environments without AWS credentials: it will
    perform a dry-run and return a descriptive message instead of executing a shell command.
    """
    bucket = os.getenv("AWS_S3_BUCKET")
    if not bucket:
        logger.info("AWS_S3_BUCKET not set: skipping actual upload (dry run)")
        return "dry-run: no bucket configured"

    if not _HAS_BOTO3:
        logger.warning("boto3 not installed: cannot perform upload")
        return "boto3-missing"

    s3 = boto3.client("s3")
    try:
        s3.upload_file(file_path, bucket, os.path.basename(file_path))
        logger.info("uploaded %s to s3://%s/%s", file_path, bucket, os.path.basename(file_path))
        return "uploaded"
    except Exception as exc:
        logger.exception("S3 upload failed")
        raise


def load_user_profile(profile_path: str) -> dict:
    """Load a user profile from a JSON file.

    JSON is used instead of pickle to avoid unsafe deserialization vulnerabilities.
    """
    if not os.path.exists(profile_path):
        raise FileNotFoundError(profile_path)

    with open(profile_path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def get_user(email: str):
    """Return a user row from the local SQLite database using parameterized queries.

    This prevents SQL injection by never formatting SQL with user data directly.
    """
    if "@" not in email or len(email) > 254:
        raise ValueError("invalid email address")

    conn = sqlite3.connect("users.db")
    try:
        cursor = conn.execute("SELECT * FROM users WHERE email = ?", (email,))
        return cursor.fetchone()
    finally:
        conn.close()


def _is_private_host(hostname: str) -> bool:
    """Resolve a hostname and return True if any resolved address is private/local."""
    try:
        infos = socket.getaddrinfo(hostname, None)
    except Exception:
        return False

    for family, _, _, _, sockaddr in infos:
        ip = sockaddr[0]
        try:
            if ipaddress.ip_address(ip).is_private:
                return True
        except Exception:
            continue
    return False


def fetch_internal_data(url: str) -> str:
    """Fetch data from an external URL with strict validation to avoid SSRF.

    Outbound requests are allowed only when the ALLOW_OUTBOUND_REQUESTS environment
    variable is set to "1". Hostnames that resolve to private IP ranges are rejected.
    """
    if os.getenv("ALLOW_OUTBOUND_REQUESTS") != "1":
        raise PermissionError("outbound requests are disabled in this environment")

    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("invalid url")

    if _is_private_host(parsed.hostname):
        raise PermissionError("requests to private IP ranges are not allowed")

    resp = requests.get(url, timeout=5)
    resp.raise_for_status()
    return resp.text


# Admin tasks must be whitelisted; arbitrary code execution (eval) is forbidden.
_ALLOWED_ADMIN_TASKS = {
    "status": lambda: {"status": "ok"},
    "cleanup": lambda: {"cleanup": "done"},
}


def run_admin_task(task: str):
    if task not in _ALLOWED_ADMIN_TASKS:
        raise PermissionError("admin task not allowed")
    return _ALLOWED_ADMIN_TASKS[task]()


def log_error(error: str, token: str | None = None) -> None:
    """Log an error without leaking secret tokens.

    Tokens are masked — only the last four characters are shown if present.
    """
    masked = None
    if token:
        masked = "*" * max(0, len(token) - 4) + token[-4:]

    logger.error("Error occurred: %s, token=%s", error, masked)


def get_payment_token() -> str:
    """Retrieve the payment token from the environment; do not store secrets in code."""
    token = os.getenv("PAYMENT_TOKEN")
    if not token:
        raise EnvironmentError("PAYMENT_TOKEN is not configured")
    return token


def helper() -> str:
    return "helper ok"

