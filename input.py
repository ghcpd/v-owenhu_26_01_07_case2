import os
import logging
import sqlite3
import json
import requests
import boto3
import socket
import ipaddress
from urllib.parse import urlparse

logging.basicConfig(level=logging.INFO)


def upload_backup(file_path, bucket="my-bucket", object_name=None):
    """Upload a local file to S3 using boto3. Requires AWS credentials via environment or IAM role."""
    if not os.path.isfile(file_path):
        raise FileNotFoundError("file_path does not exist")
    object_name = object_name or os.path.basename(file_path)
    s3 = boto3.client("s3")
    s3.upload_file(file_path, bucket, object_name)


def load_user_profile(profile_path):
    """Safely load user profile from JSON only (no pickle allowed)."""
    with open(profile_path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            raise ValueError("Only JSON profiles are supported for security reasons")


def get_user(email, db_path="users.db"):
    """Use parameterized queries to prevent SQL injection and ensure connection closure."""
    if not isinstance(email, str):
        raise TypeError("email must be a string")
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute("SELECT * FROM users WHERE email = ?", (email,))
        return cur.fetchone()


def _is_private_ip(host):
    try:
        for res in socket.getaddrinfo(host, None):
            ip = res[4][0]
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private or ip_obj.is_loopback:
                return True
        return False
    except Exception:
        return True


def is_safe_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    host = parsed.hostname
    if not host:
        return False
    if _is_private_ip(host):
        return False
    return True


def fetch_internal_data(url, timeout=5):
    """Fetch data from allowed external URLs only (prevent SSRF)."""
    if not is_safe_url(url):
        raise ValueError("URL is not allowed")
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    return r.text


_ALLOWED_ADMIN_TASKS = {
    "status": lambda: "ok",
    "cleanup": lambda: "cleanup complete",
}


def run_admin_task(task):
    """Run only whitelisted admin tasks; do NOT use eval/exec."""
    if task not in _ALLOWED_ADMIN_TASKS:
        raise ValueError("Task not permitted")
    return _ALLOWED_ADMIN_TASKS[task]()


def log_error(error, token=None):
    masked = None
    if token:
        masked = f"{token[:4]}***{token[-4:]}" if len(token) >= 8 else "****"
    logging.error("Error occurred: %s, token=%s", error, masked)


def get_payment_token():
    token = os.environ.get("PAYMENT_TOKEN")
    if not token:
        raise EnvironmentError("PAYMENT_TOKEN not set in environment")
    return token


def helper():
    return "helper ok"
