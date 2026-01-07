import os
import subprocess
import sqlite3
import json
import requests
from pathlib import Path
from urllib.parse import urlparse

# Load secrets from environment or secure config file
AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID", "")
if not AWS_ACCESS_KEY:
    raise ValueError("AWS_ACCESS_KEY_ID environment variable not set")

def upload_backup(file_path):
    """Upload backup to S3 securely using AWS CLI without shell execution."""
    try:
        # Validate file path exists
        if not Path(file_path).exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Use list-based command to avoid shell injection
        cmd = ["aws", "s3", "cp", file_path, "s3://my-bucket/"]
        result = subprocess.run(cmd, check=True, capture_output=True, timeout=300)
        return result
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"S3 upload failed: {e.stderr.decode()}")
    except Exception as e:
        raise RuntimeError(f"Upload error: {str(e)}")

def load_user_profile(profile_path):
    """Load user profile using JSON instead of unsafe pickle."""
    try:
        if not Path(profile_path).exists():
            raise FileNotFoundError(f"Profile not found: {profile_path}")
        
        # Use JSON instead of pickle for safer deserialization
        with open(profile_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in profile file: {e}")
    except Exception as e:
        raise RuntimeError(f"Profile loading error: {str(e)}")

def get_user(email):
    """Get user with parameterized SQL query to prevent injection."""
    try:
        if not email or "@" not in email:
            raise ValueError("Invalid email format")
        
        conn = sqlite3.connect("users.db")
        # Use parameterized query to prevent SQL injection
        query = "SELECT * FROM users WHERE email = ?"
        cursor = conn.execute(query, (email,))
        result = cursor.fetchone()
        conn.close()
        return result
    except sqlite3.DatabaseError as e:
        raise RuntimeError(f"Database error: {str(e)}")
    except Exception as e:
        raise RuntimeError(f"User query error: {str(e)}")

def fetch_internal_data(url):
    """Fetch data from internal URL with timeout and validation."""
    try:
        # Validate URL scheme
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("Invalid URL scheme, must be http or https")
        
        # Add timeout and error handling
        response = requests.get(url, timeout=10, verify=True)
        response.raise_for_status()
        return response.text
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Request failed: {str(e)}")
    except Exception as e:
        raise RuntimeError(f"Data fetch error: {str(e)}")

def run_admin_task(task):
    """Execute admin task safely with whitelist validation."""
    # Define allowed tasks instead of using eval
    allowed_tasks = {
        "task1": lambda: "Task 1 result",
        "task2": lambda: "Task 2 result",
        "task3": lambda: "Task 3 result",
    }
    
    if task not in allowed_tasks:
        raise ValueError(f"Task '{task}' not in allowed tasks")
    
    return allowed_tasks[task]()

def log_error(error, token=None):
    """Log errors securely without exposing sensitive tokens."""
    # Never log sensitive tokens - mask them if necessary
    if token:
        # Mask token: show only first 4 and last 4 chars
        masked_token = f"{token[:4]}...{token[-4:]}" if len(token) > 8 else "***"
        print(f"Error occurred: {error}, token={masked_token}")
    else:
        print(f"Error occurred: {error}")

def get_payment_token():
    """Retrieve payment token from environment instead of hardcoding."""
    token = os.getenv("PAYMENT_TOKEN", "")
    if not token:
        raise ValueError("PAYMENT_TOKEN environment variable not set")
    return token

def helper():
    return "helper ok"
