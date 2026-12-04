# Guide for the Superadmin  -  Craft Living (System 1)

Craft Living is a working online furniture store (customer site + admin site) written in **Python (Flask)**, with its
own database on **Supabase (PostgreSQL)**. It sends its Sales / Inventory / Customer data to **your** warehouse with a
small script. This guide shows how to get the code, connect to our database, and which files to edit so that
everything fits your warehouse.

> Everything works as it is. Please change only what you need and tell the owner before you change the database.

---

## 1. Map of the project

| If you want to change ... | Edit this |
|---|---|
| The columns we send you (names, values, Organization_ID) | the 3 **export views** at the bottom of `database/schema.sql` |
| How values are cleaned (units, spacing, rounding) | `transform()` in `etl/send_to_warehouse.py` |
| Which warehouse tables / keys we write to | `TABLES_TO_SEND` in `etl/send_to_warehouse.py` + your warehouse tables (example: `database/warehouse_schema_postgres.sql`) |
| Our organization id | `ORG_ID` in `config.py` and `'CRAFT_LIVING'` in the views |
| Where the warehouse is | the `WAREHOUSE_*` lines in `.env` |
| Website pages / look | `customer_routes.py`, `admin_routes.py`, `templates/`, `public/static/style.css` |

The full explanation of every file is in `README.md`. How the three systems plug in: `docs/FOR_GROUPMATES.md`.

---

## 2. Get the code and run it

1. Install **Python 3.9+** and **Git**.
2. Clone the repository (the owner gives you the link):
   ```
   git clone https://github.com/OWNER/craft-living.git
   cd craft-living
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to a new file called `.env` and fill it in with the values from section 3. **Never commit `.env`**
   (`.gitignore` already blocks it).
4. Check the connection: `python check_db.py`. It prints the row count of each table, or tells you what is wrong.
5. Start the website: `python app.py`, then open http://127.0.0.1:5000 (admin: `/admin`).

Demo logins: admin `admin@craftliving.ph` / `admin123`, customer `mariel@example.com` / `customer123`.

---

## 3. Connect to our Supabase database

There are two ways. Use **A** to look at / edit the database in the Supabase website, and **B** for your code and
your computer. Doing both is normal.

### A. Dashboard access (the owner invites you)
1. The **owner** opens Supabase -> **Organization** -> **Team** -> **Invite**, enters your email and picks the
   **Developer** role. (The invite link is valid for 24 hours. Note: an organization-level invite shows you every
   project in that organization.)
2. You accept the invite from your email.
3. You can now use the **Table Editor** and **SQL Editor** of the project. The Developer role cannot change project
   settings, so you cannot reset the database password by accident.

### B. Your own database login (for code)
1. The **owner** opens `database/superadmin_access.sql`, replaces `CHANGE_ME_STRONG_PASSWORD` **inside the Supabase SQL
   Editor window** (not in the file), and runs it once. This creates a login called `superadmin_dev`.
2. The owner sends you privately (not in GitHub, not in a group chat that others can read):
   the **host**, the **project id**, and the **password**. The host is in Supabase -> **Connect** -> **Session pooler**.
3. Put them in your `.env`:
   ```
   DB_HOST=<the Session pooler host>
   DB_PORT=5432
   DB_NAME=postgres
   DB_USER=superadmin_dev.<PROJECT-ID>
   DB_PASSWORD=<the password you were sent>
   ```
   The username is the role name, a dot, then the project id.
4. Run `python check_db.py`. You should see the row counts.

What this login can do: read and write the data, read the export views. It cannot change tables or views.
**To change the database structure** (for example an export view), either use the SQL Editor from option A, or send the
SQL to the owner.

> **Careful:** do **not** re-run the whole `database/schema.sql` to change one view. It deletes every table and all
> data. To change a view, run only `DROP VIEW export_sales;` followed by that one view's `CREATE VIEW ...` block.

---

## 4. Test the integration (the sync)

1. In your warehouse, create the tables (your own, or `database/warehouse_schema_postgres.sql`).
2. Put your warehouse connection in `.env`:
   ```
   WAREHOUSE_HOST=...        WAREHOUSE_PORT=5432      WAREHOUSE_DB=postgres
   WAREHOUSE_USER=...        WAREHOUSE_PASSWORD=...
   ```
3. `pip install -r etl/requirements-etl.txt`, then `python etl/send_to_warehouse.py`. Expected output:
   ```
   Sending CRAFT_LIVING data to the warehouse...
     dw_customer       4 new/changed row(s) sent
     dw_inventory     16 new/changed row(s) sent
     dw_sales         ... new/changed row(s) sent
   Done.
   ```
4. Run it again: it must say `0 new/changed`. Place an order on the website, run it once more: only the new rows go.

How it works: the script reads the views where `updated_at` is newer than the last run (it remembers that in your
`etl_log` table) and writes with `INSERT ... ON CONFLICT ... DO UPDATE`, so a row that changed is overwritten, not
duplicated. The warehouse tables need a **primary key that includes `organization_id`**, otherwise duplicates appear.

---

## 5. Working together on GitHub

- Work on a **branch** (`git checkout -b fix-views`), push it, and open a **Pull Request**. The owner reviews and merges.
- **Never commit** `.env`, passwords, or the real password in `superadmin_access.sql`.
- The live website is on Vercel. On Vercel's free plan, a **private** repository can only be deployed from commits
  written by the account owner; commits from anyone else show "Deployment blocked" (the live site keeps running its
  last good version). The owner can fix this by making the repository public, or by merging your changes on their own
  computer and pushing as themselves.

---

## 6. Things you should know

- No payment gateway (GCash / card are only labels; the admin marks orders as paid). No image upload (paste an image URL).
- No CSRF protection and only one kind of admin. Good next steps.
- The sync is run by hand from a computer. It is not part of the website.
- `updated_at` has 1-second precision: a row changed in the same second right after a sync could be missed until it
  changes again.
- Order dates are stored as Manila time (Supabase runs on UTC). Remember this if other systems store UTC.
- Free Supabase projects pause after about a week of low activity (the owner clicks **Resume project**).
- Every query opens a new database connection, so pages are a little slower than with a local database.
