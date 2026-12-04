# ------------------------------------------------------------
# make_admin.py  -  create an admin (staff) account.
# Admins can NOT sign up on the website. The Superadmin runs this:
#       python make_admin.py
# ------------------------------------------------------------
from getpass import getpass
from werkzeug.security import generate_password_hash
from db import execute, query

name = input("Admin name: ").strip()
email = input("Admin email: ").strip().lower()
password = getpass("Password (hidden): ")

if not name or not email or len(password) < 6:
    print("Name, email and a password of 6+ characters are required.")
elif query("SELECT admin_id FROM admins WHERE email = %s", (email,), one=True):
    print("That email already has an admin account.")
else:
    execute("INSERT INTO admins (name, email, password_hash) VALUES (%s, %s, %s)",
            (name, email, generate_password_hash(password)))
    print("Admin created. Log in at http://localhost:5000/admin")
