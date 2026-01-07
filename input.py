import os
import subprocess
import sqlite3
import pickle
import requests
import json
import boto3

AWS_ACCESS_KEY = os.environ.get('AWS_ACCESS_KEY')

def upload_backup(file_path):
    s3 = boto3.client('s3', aws_access_key_id=os.environ.get('AWS_ACCESS_KEY_ID'), aws_secret_access_key=os.environ.get('AWS_SECRET_ACCESS_KEY'))
    s3.upload_file(file_path, 'my-bucket', os.path.basename(file_path))

def load_user_profile(profile_path):
    with open(profile_path, "r") as f:
        return json.load(f)

def get_user(email):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    return cursor.fetchone()

def fetch_internal_data(url):
    if not url.startswith('http://internal'):
        raise ValueError("Invalid URL")
    return requests.get(url).text

def run_admin_task(task):
    # Removed eval for security; implement safe tasks here
    raise NotImplementedError("Admin tasks must be implemented securely")

def log_error(error, token):
    print(f"Error occurred: {error}")

def get_payment_token():
    return os.environ.get('PAYMENT_TOKEN')

def helper():
    return "helper ok"
