"""Administrator login with salted, hashed passwords (standard library only)."""
import hashlib
import hmac
import os
import getpass
from datetime import date

import config
from db import get_conn


def _hash(password, salt_bytes):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt_bytes, 200_000).hex()


def create_user(username, password):
    salt = os.urandom(16)
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users(username, salt, password_hash, created_on) "
            "VALUES (%s, %s, %s, %s)",
            (username, salt.hex(), _hash(password, salt), date.today()))
        conn.commit()
    finally:
        conn.close()


def _first_run_setup(cur):
    cur.execute("SELECT COUNT(*) AS n FROM users")
    if cur.fetchone()["n"] > 0:
        return
    print("\nFirst run: create the administrator account.")
    while True:
        username = input("  Choose a username: ").strip()
        if len(username) >= 3:
            break
        print("  Username must have at least 3 characters.")
    while True:
        pw = getpass.getpass(f"  Choose a password (min {config.MIN_PASSWORD_LEN} chars): ")
        if len(pw) < config.MIN_PASSWORD_LEN:
            print("  Password too short.")
            continue
        if pw != getpass.getpass("  Confirm password: "):
            print("  Passwords do not match.")
            continue
        break
    create_user(username, pw)
    print("  Account created. Please log in.\n")


def login():
    """Return the username on success, or None after too many failed attempts."""
    conn = get_conn()
    conn.autocommit = True      # read-only here; avoids stale transaction snapshots
    try:
        cur = conn.cursor(dictionary=True)
        _first_run_setup(cur)
        for attempt in range(1, config.MAX_LOGIN_ATTEMPTS + 1):
            username = input("Username: ").strip()
            password = getpass.getpass("Password: ")
            cur.execute("SELECT * FROM users WHERE username=%s", (username,))
            row = cur.fetchone()
            if row and hmac.compare_digest(
                    _hash(password, bytes.fromhex(row["salt"])), row["password_hash"]):
                return username
            left = config.MAX_LOGIN_ATTEMPTS - attempt
            print(f"  Invalid username or password. Attempts left: {left}")
        print("Too many failed attempts. Exiting.")
        return None
    finally:
        conn.close()
