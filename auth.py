"""Simple but real login: passwords are salted and hashed (PBKDF2), never stored in plain text."""
import hashlib, hmac, os, re, secrets, smtplib, ssl, time
from datetime import date
from email.message import EmailMessage
import streamlit as st
import db

ROLES = ["Farm Owner", "Veterinarian", "Buyer"]   # Phase 2 adds Manager and Worker

def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 120_000).hex()

def _secret(name):
    try:
        return st.secrets[name]
    except Exception:
        return None

def _send_email(to, code):
    sender, app_password = _secret("SMTP_EMAIL"), _secret("SMTP_APP_PASSWORD")
    if not sender or not app_password:
        raise RuntimeError("Email settings are missing in secrets.")
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = "Your LivestockChain code", sender, to
    msg.set_content(f"Your LivestockChain verification code is {code}. It expires in 10 minutes.")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context(), timeout=20) as server:
        server.login(sender, app_password.replace(" ", ""))
        server.send_message(msg)

def _code_hash(code):
    return hashlib.sha256(code.encode()).hexdigest()

def start_signup(username, full_name, role, password, email):
    """Checks the form and emails a code. Returns (ok, message, pending_signup)."""
    username, email = username.strip().lower(), email.strip().lower()
    if not re.fullmatch(r"[a-z0-9_.]{3,20}", username):
        return False, "Username must be 3 to 20 characters (a-z, 0-9, _ or . only).", None
    if not full_name.strip():
        return False, "Please enter your full name.", None
    if not re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+", email):
        return False, "Please enter a valid email address.", None
    if role not in ROLES:
        return False, "Please choose a role.", None
    if len(password) < 6:
        return False, "Password must be at least 6 characters.", None
    if db.q("SELECT 1 FROM users WHERE username=?", (username,)):
        return False, "This username is already taken.", None
    if db.q("SELECT 1 FROM users WHERE email=?", (email,)):
        return False, "An account already uses this email.", None
    code = f"{secrets.randbelow(10**6):06d}"
    try:
        _send_email(email, code)
    except Exception as e:
        return False, f"Could not send the code: {e}", None
    salt = os.urandom(16).hex()
    pending = {"username": username, "full_name": full_name.strip(), "role": role, "email": email,
               "salt": salt, "pw_hash": _hash(password, salt), "code": _code_hash(code),
               "expires": time.time() + 600, "tries": 0}
    return True, f"A 6-digit code was sent to {email}.", pending

def finish_signup(pending, code):
    """Creates the account only if the code is right. Returns (ok, message)."""
    if time.time() > pending["expires"]:
        return False, "The code has expired. Press Start again."
    if pending["tries"] >= 5:
        return False, "Too many wrong attempts. Press Start again."
    if not hmac.compare_digest(_code_hash(code.strip()), pending["code"]):
        pending["tries"] += 1
        return False, "Wrong code."
    if db.q("SELECT 1 FROM users WHERE username=? OR email=?", (pending["username"], pending["email"])):
        return False, "This username or email was just taken. Press Start again."
    _insert(pending["username"], pending["full_name"], pending["role"], pending["salt"], pending["pw_hash"], pending["email"])
    return True, "Account created. You can log in now."

def _insert(username, full_name, role, salt, pw_hash, email=None):
    db.run("INSERT INTO users(username,full_name,role,salt,pw_hash,created,email) VALUES(?,?,?,?,?,?,?)",
           (username, full_name, role, salt, pw_hash, str(date.today()), email))

def login(username, password):
    rows = db.q("SELECT * FROM users WHERE username=?", (username.strip().lower(),))
    if not rows:
        return None
    u = rows[0]
    return u if _hash(password, u["salt"]) == u["pw_hash"] else None

def ensure_demo_users():
    """Demo accounts use the private DEMO_PASSWORD from secrets. The old public passwords are removed."""
    shared = _secret("DEMO_PASSWORD")
    demo = [("owner", "Demo Farm Owner", "Farm Owner", "owner123"),
            ("vet", "Dr. Demo Vet", "Veterinarian", "vet123"),
            ("buyer", "Demo Buyer", "Buyer", "buyer123")]
    for username, name, role, old in demo:
        rows = db.q("SELECT salt, pw_hash FROM users WHERE username=? AND email IS NULL", (username,))
        if rows and _hash(old, rows[0]["salt"]) == rows[0]["pw_hash"]:
            db.run("DELETE FROM users WHERE username=?", (username,))
        if shared and not db.q("SELECT 1 FROM users WHERE username=?", (username,)):
            salt = os.urandom(16).hex()
            _insert(username, name, role, salt, _hash(str(shared), salt))
