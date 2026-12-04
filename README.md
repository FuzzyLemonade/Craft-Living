# Craft Living - Customer + Admin System (System 1)

> **Superadmin: start with [`docs/FOR_SUPERADMIN.md`](docs/FOR_SUPERADMIN.md).** It explains how to connect to our database, which files to edit, and how to test the sync.

A simple online furniture store with an admin page, built with **Python (Flask), PostgreSQL on Supabase, HTML/CSS and a little JavaScript**.
It also sends its data to the **Superadmin Data Warehouse**, exactly like the Superadmin's diagram:

```
 System 1: Customer + Admin  (Craft Living)  ----\
 System 2: Customer + Admin  (Craft Paper)   -----+---->  1 Superadmin Data Warehouse
 System 3: Customer + Admin  (Craft Source)  ----/
```

Each system keeps its **own database** (ours and the warehouse are both on Supabase, in two separate projects). A small script (`etl/send_to_warehouse.py`) copies new/changed rows
into the warehouse. Nothing flows the other way.

---

## 1. How to run it (about 15 minutes)

Our database lives on **Supabase** (PostgreSQL, hosted online), so there is no database to install for the website.

1. Install **Python 3.9+**. In the project folder:
   ```
   pip install -r requirements.txt
   ```
2. Create a free project at https://supabase.com. Remember the **database password** you choose.
3. In Supabase open **SQL Editor -> New query**, paste a file, click **Run**. Do these two **in this order**:
   1. `database/schema.sql`       (tables, triggers, export views)
   2. `database/sample_data.sql`  (demo products, customers, orders)

   Supabase asks you to confirm `schema.sql` because it contains `DROP`. Confirm it.
4. Click the green **Connect** button -> **Session pooler**. Copy `.env.example` to a new file named `.env`
   and fill in the host, user and your database password. (`.env` holds your secrets and is never uploaded to GitHub.)
5. Check the connection with `python check_db.py` (it prints the row count of each table), then start the website:
   ```
   python app.py
   ```
   Customer site: http://127.0.0.1:5000  -  Admin site: http://127.0.0.1:5000/admin

Only for the warehouse sync: the warehouse is the **Superadmin's Supabase project**. Ask them for its host, user and
password (their **Connect -> Session pooler**) and put them in `.env` (the `WAREHOUSE_*` lines), then
`pip install -r etl/requirements-etl.txt`. To practice before the real warehouse exists, create a second free Supabase project
and run `database/warehouse_schema_postgres.sql` in it. The website itself does not need any of this.

### Putting the website online (Vercel)
1. Push the project to a GitHub repo (`.env` is ignored by git, so your passwords stay on your computer). On Vercel's free plan, a **private** repo is only deployed from the owner's own commits; if other people push, make the repo **public** (it contains no secrets).
2. In Supabase click **Connect** -> **Transaction pooler** (port **6543**, the setting meant for Vercel).
3. At https://vercel.com/new import the repo. Vercel detects Flask by itself.
4. Before pressing Deploy, add these **Environment Variables** (same names as `.env.example`):
   `DB_HOST`, `DB_PORT` (6543), `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `SECRET_KEY`.
5. Deploy. Then set **Settings -> Functions -> Function Region** to the region nearest your Supabase project
   and redeploy (this removes most of the slowness).
6. Admin accounts are still made from your own computer: `python make_admin.py` (it uses your `.env`).
7. The warehouse sync still runs on your computer (`python etl/send_to_warehouse.py`), never on Vercel.

**Demo logins**

| Who | Email | Password |
|---|---|---|
| Admin (staff) | admin@craftliving.ph | admin123 |
| Customer | mariel@example.com | customer123 |

> Re-running `schema.sql` deletes our tables and starts fresh.

---

## 2. What you can do

**Customer site** (`/`)
- Landing page: *Recommended for you* (based on past purchases, or best sellers for guests), *New arrivals*, *On sale*, shop by category
- Shop page: **search**, filter by category / on sale / new, **sort** (newest, price low-high, price high-low, name, biggest discount)
- Product page, **cart**, **checkout** (address + payment method), **receipt** (printable)
- Register / log in, **My orders** (past purchases with receipts)

**Admin site** (`/admin`)
- Login (admins are NOT created on the website - the Superadmin adds them with `python make_admin.py`)
- Dashboard: sales this month, orders, pending orders, customers, recent orders, low-stock list
- Products: add / edit / delete (or hide), sale price, "new" tag
- Orders: filter by status, change status (cancelling puts stock back), mark as paid, view receipt
- Customers: list + search, orders count, total spent
- Inventory: update stock of finished products and raw materials, add a material

---

## 3. The files (read them in this order)

| File | What it does |
|---|---|
| `config.py` | Settings: store name, delivery fee, categories; reads passwords from `.env` |
| `.env.example` | Template for `.env` (your database password and secret key) |
| `db.py` | Two helpers: `query()` for SELECT, `execute()` for INSERT/UPDATE/DELETE |
| `app.py` | Starts Flask, connects the two route files, small helpers for the HTML |
| `customer_routes.py` | Every customer page (one Python function per page) |
| `admin_routes.py` | Every admin page |
| `templates/` | The HTML pages (Jinja is just HTML with `{{ values }}` and `{% loops %}`) |
| `public/static/style.css` | All the styling (one file) |
| `public/static/app.js` | 3 tiny JS jobs: confirm before delete, print button, hide success message |
| `database/schema.sql` | Tables, `updated_at` triggers + the 3 export views (PostgreSQL) |
| `database/sample_data.sql` | Demo data |
| `database/warehouse_schema_postgres.sql` | The Superadmin's warehouse for Supabase (simple version; the Superadmin can use their own instead) |
| `database/warehouse_schema.sql` | The original MySQL version of the warehouse. Not used anymore, kept as it was |
| `etl/send_to_warehouse.py` | Reads our Supabase views, sends new/changed data to the Superadmin's Supabase warehouse |
| `etl/send_to_warehouse_mysql.py` | Same script for groupmates whose own database is MySQL (it also sends to the Supabase warehouse) |
| `make_admin.py` | Creates an admin account |
| `check_db.py` | Checks that this computer can reach the database (run it first) |
| `database/superadmin_access.sql` | Gives the Superadmin their own limited database login |
| `docs/FOR_SUPERADMIN.md` | Guide for the Superadmin: connect, edit, test, collaborate |

### How one page works (the same everywhere)
```
Browser asks for /shop?q=sofa
   -> shop() in customer_routes.py runs
   -> it runs a SQL query:  SELECT ... FROM products WHERE name LIKE '%sofa%' ...
   -> it gives the rows to shop.html
   -> shop.html loops over them and the browser shows the page
```

### Checkout in plain words (`checkout()` in `customer_routes.py`)
1. Save the order (`orders` table). 2. For each cart item: take stock off the product
(only if enough is left) and save a row in `order_items`. 3. If anything fails, **roll back**, so
you never get half an order. 4. Empty the cart and show the receipt.

---

## 4. The database

```
customers --< orders >-- order_items --> products
                                          materials   (raw materials, stand-alone)
admins     (staff logins)
```
`--<` means "one to many": one customer has many orders, one order has many items.

| Table | Main columns |
|---|---|
| `customers` | customer_id, customer_type (Individual/Corporate), name, email, password_hash, phone, address |
| `admins` | admin_id, name, email, password_hash |
| `products` | product_id, name, category, price, sale_price (empty = not on sale), stock, reorder_level, is_new, is_active |
| `materials` | material_id, name, unit, quantity, reorder_level |
| `orders` | order_id, customer_id, order_date, status, payment_method, payment_status, delivery_address, delivery_fee, total_amount |
| `order_items` | order_id, product_id, quantity, unit_price (the price paid) |

Order statuses: Pending -> Confirmed -> Ready for Delivery -> Delivered (or Cancelled).
Passwords are never stored as text, only hashed (`generate_password_hash`).

**`updated_at` on every table** is filled in by a small PostgreSQL **trigger** (`set_updated_at()` in `schema.sql`),
so the database writes "last changed" by itself. (MySQL had `ON UPDATE CURRENT_TIMESTAMP`; PostgreSQL does not.)
The warehouse sync depends on it. Times are stored as Manila time (`manila_now()`) because Supabase runs on UTC.

---

## 5. Integration with the Superadmin (the important part for the group)

The Team Guidelines say every system must provide the same **Sales, Inventory and Customer** columns.
We do that with three **views** (a view is a saved SELECT) at the bottom of `schema.sql`:

| View | Columns |
|---|---|
| `export_customer` | Customer_ID, Organization_ID, Customer_Type, Name, Contact_Email, Registration_Date, updated_at |
| `export_inventory` | Item_ID, Organization_ID, Item_Name, Category, Quantity_On_Hand, Reorder_Level, Last_Updated, Status, updated_at |
| `export_sales` | Order_ID, Organization_ID, Customer_ID, Product_ID, Quantity, Unit_Price, Total_Amount, Order_Date, Order_Status, updated_at |

`etl/send_to_warehouse.py` then does **E**xtract -> **T**ransform -> **L**oad:

1. **Extract**: `SELECT * FROM export_sales WHERE updated_at > (last time we synced)` (from Supabase, with `psycopg2`)
2. **Transform**: trim text, round money to 2 decimals (add your own rules here)
3. **Load**: `INSERT INTO dw_sales ... ON CONFLICT ... DO UPDATE` in the warehouse (insert, or overwrite if the row already exists)
4. Write a line in the warehouse `etl_log` so the next run knows where to continue

The warehouse tables have the same columns plus `Organization_ID` as part of the key, so rows
from different systems never clash. **Your groupmates only change:** `'CRAFT_LIVING'` in their views,
and their database name in `config.py`. See `docs/FOR_GROUPMATES.md`.

---

## 6. Demo script for your presentation (about 5 minutes)

1. Show the diagram (3 systems -> 1 warehouse) and say: "we are System 1".
2. **Customer**: open the site as a guest -> search "sofa" -> sort by price -> log in as Mariel -> add a product -> checkout -> show the receipt -> *My orders*.
3. **Admin** (`/admin`): the new order appears on the dashboard -> open it -> change the status to Confirmed -> mark as paid -> show Inventory (stock went down).
4. **Integration**: in a terminal run `python etl/send_to_warehouse.py` -> rows are sent. In the warehouse's Supabase
   SQL Editor: `SELECT * FROM dw_sales;` -> our rows are there with `organization_id = CRAFT_LIVING`.
5. Run the script again -> "0 new rows" (it only sends changes). Place another order, run it again -> only the new rows go.

**Likely questions**
- *Why a view?* So all groups expose the same column names without changing their own tables.
- *Why ON CONFLICT DO UPDATE?* If an order's status changes, the same row is sent again and simply overwrites the old one.
- *Why not read the other systems' databases directly?* Each system owns its data; the warehouse only receives what we choose to send.

---

## 7. Known limits (be honest about these in the Q&A)

- No payment gateway: GCash/card are just labels; the admin marks an order as paid.
- No image upload: paste an image URL (placeholders show a letter instead).
- No CSRF protection and no admin roles (one kind of admin). Good next steps.
- The sync is run by hand (or with Windows Task Scheduler / cron). `updated_at` has 1-second precision.
- Raw materials are tracked, but are not linked to products yet.
- Every query opens a new connection to Supabase (no connection pool), so pages are a little slower than with a local database.
- Free Supabase projects are paused after about a week of low activity. Before a demo, open the Supabase dashboard (use **Resume project** if it is paused).
