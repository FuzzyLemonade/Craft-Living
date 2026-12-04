# ------------------------------------------------------------
# config.py  -  all settings. Passwords/secrets come from .env (see below), not from this file
# ------------------------------------------------------------

import os

# Secrets are NOT written in this file. They come from environment variables:
#   - on your computer: from a file called .env (copy .env.example to .env and fill it in)
#   - on Vercel:        from Project Settings -> Environment Variables
try:
    from dotenv import load_dotenv
    load_dotenv()                  # reads .env if it exists (it is ignored by git)
except ImportError:
    pass                           # python-dotenv not installed: real environment variables still work

# This system's own database: Supabase (PostgreSQL)
# Supabase dashboard -> click the green "Connect" button -> copy host, port, user.
#   running on your computer : "Session pooler"     (port 5432)
#   running on Vercel        : "Transaction pooler" (port 6543)
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "YOUR-POOLER-HOST.pooler.supabase.com"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ.get("DB_NAME", "postgres"),
    "user": os.environ.get("DB_USER", "postgres.YOUR-PROJECT-ID"),   # keep the "postgres." part
    "password": os.environ.get("DB_PASSWORD", ""),                   # your Supabase DATABASE password
    "sslmode": "require",
}

# The Superadmin's data warehouse = the SUPERADMIN's Supabase project (a different project from ours).
# Only the ETL script uses it, and it runs on YOUR computer, not on Vercel.
# Ask the Superadmin for: host, user, password (Supabase -> Connect -> Session pooler).
WAREHOUSE_DB_CONFIG = {
    "host": os.environ.get("WAREHOUSE_HOST", "SUPERADMIN-POOLER-HOST.pooler.supabase.com"),
    "port": int(os.environ.get("WAREHOUSE_PORT", "5432")),
    "dbname": os.environ.get("WAREHOUSE_DB", "postgres"),
    "user": os.environ.get("WAREHOUSE_USER", "postgres.SUPERADMIN-PROJECT-ID"),
    "password": os.environ.get("WAREHOUSE_PASSWORD", ""),
    "sslmode": "require",
}

SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-to-any-random-text")   # Flask login sessions
STORE_NAME = "Craft Living"
ORG_ID = "CRAFT_LIVING"          # must match the Organization_ID in the export views (schema.sql)
DELIVERY_FEE = 850               # flat delivery fee in pesos

CATEGORIES = [
    "Dining Tables", "Dining Chairs", "Office Desks", "Bed Frames", "Wardrobes",
    "Bookshelves", "Sofas", "Coffee Tables", "TV Stands",
]
ORDER_STATUSES = ["Pending", "Confirmed", "Ready for Delivery", "Delivered", "Cancelled"]
PAYMENT_METHODS = ["Cash on Delivery", "GCash / Maya", "Credit / Debit Card", "Bank Transfer"]
