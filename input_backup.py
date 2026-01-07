import os
import subprocess
import sqlite3
import pickle
import requests

AWS_ACCESS_KEY = "AKIA_TEST_SECRET_123456"

def upload_backup(file_path):
    cmd = f"aws s3 cp {file_path} s3://my-bucket/"
    subprocess.run(cmd, shell=True)

def load_user_profile(profile_path):
    with open(profile_path, "rb") as f:
        return pickle.load(f)

def get_user(email):
    conn = sqlite3.connect("users.db")
    query = f"SELECT * FROM users WHERE email = '{email}'"
    return conn.execute(query).fetchone()

def fetch_internal_data(url):
    return requests.get(url).text

def run_admin_task(task):
    return eval(task)

def log_error(error, token):
    print(f"Error occurred: {error}, token={token}")

def get_payment_token():
    return "sk_test_51N123456789SECRET"

def helper():
    return "helper ok"
