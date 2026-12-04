# ------------------------------------------------------------------
# send_to_warehouse.py   -   Craft Living  ->  Superadmin Data Warehouse
#
#   System 1 (Customer + Admin)  ---->  Superadmin Data Warehouse
#   (our data lives in our own Supabase project; the warehouse is the Superadmin's Supabase project)
#
# Run it from the project folder (any time, as often as you like):
#       python etl/send_to_warehouse.py
#
# It does the 3 ETL steps from the Team Guidelines, for 3 tables:
#   EXTRACT   read only the NEW or CHANGED rows from our export views in Supabase (updated_at)
#   TRANSFORM clean the values so every group's data looks the same
#   LOAD      write the rows into the warehouse (INSERT ... ON CONFLICT DO UPDATE = insert, or overwrite if it exists)
#
# GROUPMATES: this copy reads from PostgreSQL (Supabase). If YOUR database is MySQL, copy
# etl/send_to_warehouse_mysql.py instead. Both send into the Superadmin's PostgreSQL warehouse.
# ------------------------------------------------------------------
import os
import sys
from datetime import datetime
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # so "import config" works
import psycopg2                              # used for BOTH databases (ours and the warehouse)
from psycopg2.extras import RealDictCursor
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
    cursor = source.cursor()                  # gives dict rows (see main(): RealDictCursor)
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
    source = psycopg2.connect(cursor_factory=RealDictCursor, **config.DB_CONFIG)   # our own database (Supabase)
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
