import os
import sqlite3
import json
import logging
import requests
import boto3
from urllib.parse import urlparse
import ipaddress
from typing import Optional

# Configure logging
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Secrets should come from environment or a secrets manager
AWS_ACCESS_KEY = os.environ.get("AWS_ACCESS_KEY")
PAYMENT_TOKEN = os.environ.get("PAYMENT_TOKEN")

if not AWS_ACCESS_KEY:
    logger.warning("AWS_ACCESS_KEY not set in environment; S3 operations will be disabled")

if not PAYMENT_TOKEN:
    logger.warning("PAYMENT_TOKEN not set in environment; payment operations will be disabled")


def upload_backup(file_path: str, bucket: str = "my-bucket"):
    """Upload a file to S3 using boto3. This avoids shell injection risks by not invoking a shell.

    Args:
        file_path: Path to the local file to upload.
        bucket: S3 bucket name.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError("file_path does not exist")

    if not AWS_ACCESS_KEY:
        raise RuntimeError("AWS credentials not configured")

    s3 = boto3.client('s3')
    key = os.path.basename(file_path)
    try:
        s3.upload_file(file_path, bucket, key)
        logger.info("Uploaded %s to s3://%s/%s", file_path, bucket, key)
    except Exception as e:
        logger.exception("Failed to upload backup: %s", e)
        raise


def load_user_profile(profile_path: str):
    """Safely load a user profile from JSON. Disallow pickle deserialization to avoid arbitrary code execution."""
    if not os.path.exists(profile_path):
        raise FileNotFoundError("profile_path does not exist")

    # Only accept JSON files
    with open(profile_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Basic validation
    if not isinstance(data, dict):
        raise ValueError("Invalid profile format")

    return data


def get_user(email: str):
    """Retrieve a user by email using parameterized queries to avoid SQL injection."""
    conn = sqlite3.connect("users.db")
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        row = cur.fetchone()
        return row
    finally:
        conn.close()


def _is_private_host(hostname: str) -> bool:
    """Return True if hostname is a loopback or private IP address."""
    try:
        ip = ipaddress.ip_address(hostname)
        return ip.is_private or ip.is_loopback
    except ValueError:
        # Not an IP address; resolve is left out to avoid DNS-based SSRF risks
        if hostname in ("localhost",):
            return True
        return False


def fetch_internal_data(url: str, timeout: float = 5.0) -> str:
    """Fetch data from an external URL with validation and timeouts to reduce SSRF/DoS risk."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Unsupported URL scheme")

    hostname = parsed.hostname
    if not hostname:
        raise ValueError("Invalid URL")

    if _is_private_host(hostname):
        raise ValueError("Access to private or loopback addresses is not allowed")

    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as e:
        logger.exception("Request failed: %s", e)
        raise


# Allow-listed admin tasks only
_ALLOWED_ADMIN_TASKS = {
    'status': lambda: {'status': 'ok'},
    'help': lambda: {'available_tasks': list(_ALLOWED_ADMIN_TASKS.keys())}
}


def run_admin_task(task: str):
    """Execute an allowed admin task by name. Do not evaluate arbitrary code."""
    if task not in _ALLOWED_ADMIN_TASKS:
        raise ValueError("Task not allowed")

    try:
        return _ALLOWED_ADMIN_TASKS[task]()
    except Exception:
        logger.exception("Admin task failed: %s", task)
        raise


def _redact_token(token: Optional[str]) -> str:
    if not token:
        return ""
    if len(token) <= 8:
        return "REDACTED"
    return f"{token[:4]}...{token[-4:]}"


def log_error(error: str, token: Optional[str] = None):
    """Log an error and redact any sensitive tokens."""
    safe_token = _redact_token(token)
    logger.error("Error occurred: %s, token=%s", error, safe_token)


def get_payment_token() -> str:
    """Return payment token from environment. Do not hardcode secrets."""
    token = PAYMENT_TOKEN
    if not token:
        raise RuntimeError("Payment token is not configured")
    return token


def helper():
    return "helper ok"
