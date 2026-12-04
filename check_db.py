# ------------------------------------------------------------
# check_db.py  -  run this FIRST:   python check_db.py
# It tells you whether this computer can reach the Supabase database,
# and how many rows each table has. It changes nothing.
# ------------------------------------------------------------
import sys
import config
import db

TABLES = ["customers", "admins", "products", "materials", "orders", "order_items"]


def explain(error):
    """Turn the most common error messages into plain advice."""
    text = str(error).lower()
    if not config.DB_CONFIG["password"]:
        return "DB_PASSWORD is empty. Copy .env.example to .env and fill it in (see README, section 1)."
    if "tenant or user not found" in text:
        return "The username is wrong. With the Supabase pooler it must look like  postgres.YOUR-PROJECT-ID  (or  yourrole.YOUR-PROJECT-ID)."
    if "password authentication failed" in text:
        return "The username exists but the password is wrong (check DB_PASSWORD; it is the DATABASE password, not your Supabase login)."
    if "could not translate host name" in text or "name or service not known" in text:
        return "The host is wrong. Copy it again from Supabase -> Connect -> Session pooler."
    if "timeout" in text or "unreachable" in text or "refused" in text:
        return "Cannot reach the server. Use the Session pooler host (not 'Direct connection', which needs IPv6) and port 5432."
    if "does not exist" in text and "relation" in text:
        return "Connected, but the tables are missing. Run database/schema.sql, then database/sample_data.sql in the Supabase SQL Editor."
    if "permission denied" in text:
        return "Connected, but this login is not allowed to read that table. Ask the project owner to run database/superadmin_access.sql."
    return "Read the message above. If it does not help, send it to whoever manages the project."


def main():
    cfg = config.DB_CONFIG
    print(f"Connecting to {cfg['host']}:{cfg['port']} as {cfg['user']} ...")
    try:
        version = db.query("SELECT version() AS v", one=True)["v"]
        print("Connected OK:", version.split(" on ")[0])
        for table in TABLES:
            n = db.query(f"SELECT COUNT(*) AS n FROM {table}", one=True)["n"]
            print(f"  {table:12} {n} row(s)")
    except Exception as error:
        print("\nPROBLEM:", str(error).strip())
        print("HINT:   ", explain(error))
        sys.exit(1)
    print("\nAll good. You can start the website with:  python app.py")


if __name__ == "__main__":
    main()
