# ------------------------------------------------------------------
# send_to_warehouse_mysql.py   -   YOUR MySQL system  ->  Superadmin Data Warehouse (PostgreSQL)
#
#   System 1 (Customer + Admin)  ---->  Superadmin Data Warehouse
#   (your data lives in MySQL; the warehouse is the Superadmin's Supabase / PostgreSQL project)
#
# Run it from the project folder (any time, as often as you like):
#       python etl/send_to_warehouse_mysql.py     (pip install mysql-connector-python psycopg2-binary)
#
# It does the 3 ETL steps from the Team Guidelines, for 3 tables:
#   EXTRACT   read only the NEW or CHANGED rows from your export views in MySQL (updated_at)
#   TRANSFORM clean the values so every group's data looks the same
#   LOAD      write the rows into the warehouse (INSERT ... ON CONFLICT DO UPDATE = insert, or overwrite if it exists)
#
# This is the copy for groupmates whose OWN database is MySQL. Craft Living itself uses
# etl/send_to_warehouse.py (its own database is Supabase). In config.py, DB_CONFIG must be YOUR MySQL
# settings (host, user, password, database) and WAREHOUSE_DB_CONFIG the Superadmin's Supabase settings.
# ------------------------------------------------------------------
import os
import sys
from datetime import datetime
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # so "import config" works
import mysql.connector                      # your own database (MySQL)
import psycopg2                              # the warehouse (Superadmin's Supabase / PostgreSQL)
import config

# (view in OUR database  ->  table in the WAREHOUSE  ->  that table's primary key, in lowercase)
# The primary key tells PostgreSQL when a row "already exists" so it can overwrite it.
TABLES_TO_SEND = [
    ("export_customer",  "dw_customer",  ["organization_id", "customer_id"]),
    ("export_inventory", "dw_inventory", ["organization_id", "item_id"]),
    ("export_sales",     "dw_sales",     ["organization_id", "order_id", "product_id"]),
]


def extract(source, view_name, since):
    """EXTRACT: get rows that changed after 'since'."""
    cursor = source.cursor(dictionary=True)   # rows as dicts
    cursor.execute(f"SELECT * FROM {view_name} WHERE updated_at > %s ORDER BY updated_at", (since,))
    rows = cursor.fetchall()
    cursor.close()
    return rows


def transform(row):
    """TRANSFORM: clean one row. Add more rules here if your data needs them
    (for example: convert 'pcs' to 'pc', or 'kg' to 'g' so units match across systems)."""
    clean = {}
    for column, value in row.items():
        if isinstance(value, str):
            value = value.strip()                       # remove extra spaces
        elif isinstance(value, (Decimal, float)):
            value = round(value, 2)                     # money always has 2 decimals
        clean[column] = value
    return clean


def load(warehouse, table_name, key_columns, rows):
    """LOAD: write rows into the warehouse table.
    New row -> inserted.  Row that already exists (same primary key) -> overwritten with the new values."""
    if not rows:
        return
    columns = list(rows[0].keys())
    changeable = [c for c in columns if c.lower() not in key_columns]     # everything except the key
    sql = "INSERT INTO {} ({}) VALUES ({}) ON CONFLICT ({}) DO UPDATE SET {}".format(
        table_name,
        ", ".join(columns),
        ", ".join(["%s"] * len(columns)),
        ", ".join(key_columns),
        ", ".join(f"{c} = EXCLUDED.{c}" for c in changeable))
    cursor = warehouse.cursor()
    for row in rows:
        cursor.execute(sql, [row[c] for c in columns])
    cursor.close()


def last_sync_time(warehouse, table_name):
    """Where did we stop last time? (stored in the warehouse's etl_log table)"""
    cursor = warehouse.cursor()
    cursor.execute("SELECT MAX(synced_up_to) FROM etl_log WHERE organization_id = %s AND table_name = %s",
                   (config.ORG_ID, table_name))
    result = cursor.fetchone()[0]
    cursor.close()
    return result or datetime(2000, 1, 1)               # never synced before -> send everything


def write_log(warehouse, table_name, rows_sent, synced_up_to):
    cursor = warehouse.cursor()
    cursor.execute("INSERT INTO etl_log (organization_id, table_name, rows_sent, synced_up_to) VALUES (%s, %s, %s, %s)",
                   (config.ORG_ID, table_name, rows_sent, synced_up_to))
    cursor.close()


def main():
    source = mysql.connector.connect(**config.DB_CONFIG)                          # your own database (MySQL)
    warehouse = psycopg2.connect(**config.WAREHOUSE_DB_CONFIG)                    # the Superadmin's database (Supabase)
    try:
        print(f"Sending {config.ORG_ID} data to the warehouse...")
        for view_name, table_name, key_columns in TABLES_TO_SEND:
            since = last_sync_time(warehouse, table_name)
            rows = [transform(r) for r in extract(source, view_name, since)]
            load(warehouse, table_name, key_columns, rows)
            newest = max((r["updated_at"] for r in rows), default=since)    # remember where we stopped
            write_log(warehouse, table_name, len(rows), newest)
            warehouse.commit()          # all-or-nothing per table: an error above sends nothing for this table
            print(f"  {table_name:14} {len(rows):4} new/changed row(s) sent")
        print("Done.")
    finally:
        source.close()
        warehouse.close()


if __name__ == "__main__":
    main()
