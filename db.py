# ------------------------------------------------------------
# db.py  -  tiny helpers so every route can talk to the database in one line
#           (PostgreSQL on Supabase, through the psycopg2 library)
# ------------------------------------------------------------
import psycopg2
from psycopg2.extras import RealDictCursor
import config


def get_connection():
    """Open a new connection to this system's Supabase database.
    Rows come back as dicts, e.g. row["name"] (same as before)."""
    return psycopg2.connect(cursor_factory=RealDictCursor, **config.DB_CONFIG)


def query(sql, params=(), one=False):
    """Run a SELECT. Returns a list of dicts (or one dict / None if one=True)."""
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            rows = cursor.fetchall()
    finally:
        conn.close()                      # always close, even if the query failed
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=(), returning=None):
    """Run an INSERT / UPDATE / DELETE.

    PostgreSQL has no 'lastrowid' like MySQL. To get the id of a NEW row, name its id column:
        new_id = execute("INSERT INTO customers (...) VALUES (...)", params, returning="customer_id")
    (only pass column names written by us, never text typed by a user)
    """
    if returning:
        sql += " RETURNING " + returning
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            new_id = cursor.fetchone()[returning] if returning else None
        conn.commit()
    finally:
        conn.close()                      # closing without commit() undoes the change
    return new_id
