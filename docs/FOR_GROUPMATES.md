# How to plug YOUR system into the Superadmin warehouse

Our Superadmin's design: **every system keeps its own database and sends its data to one warehouse.**

```
 System 1 (Craft Living)   ----\
 System 2 (Craft Paper)    -----+---->  Superadmin Data Warehouse
 System 3 (Craft Source)   ----/
```

You do **not** need to copy our website. You only need to match these 4 things.

> **Note:** the Superadmin's warehouse is a **Supabase (PostgreSQL)** database, and Craft Living's own database is
> Supabase too, so `etl/send_to_warehouse.py` reads from PostgreSQL and writes to PostgreSQL. If **your** own database is
> MySQL, copy `etl/send_to_warehouse_mysql.py` instead (reads your MySQL, writes to the Supabase warehouse).
> The views, column names and Organization_IDs below are unchanged. In the warehouse the columns are stored in
> lowercase (`order_id`, not `Order_ID`); the script handles that for you.

## 1. Use your own Organization ID
| System | Organization_ID |
|---|---|
| Craft Living | `CRAFT_LIVING` |
| Craft Paper & Co. | `CRAFT_PAPER` |
| Craft Source | `CRAFT_SOURCE` |

## 2. Add `updated_at` to every table that feeds the warehouse
```sql
updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
```
MySQL updates it by itself whenever a row changes. Without it the sync cannot find new/changed rows.

## 3. Create these 3 views in YOUR database (exact column names!)
Use ours in `database/schema.sql` (bottom of the file) as the example. Change only the table/column names on the right of `AS`, and `'CRAFT_LIVING'`.

| View name | Columns (in this order) |
|---|---|
| `export_customer` | Customer_ID, Organization_ID, Customer_Type, Name, Contact_Email, Registration_Date, updated_at |
| `export_inventory` | Item_ID, Organization_ID, Item_Name, Category, Quantity_On_Hand, Reorder_Level, Last_Updated, Status, updated_at |
| `export_sales` | Order_ID, Organization_ID, Customer_ID, Product_ID, Quantity, Unit_Price, Total_Amount, Order_Date, Order_Status, updated_at |

Rules:
- `Customer_Type` is `Individual` or `Corporate`.
- `Status` in inventory is `In Stock`, `Low Stock` or `Out of Stock`.
- `export_sales` has **one row per product in an order** (join your orders table and your order-items table). `Total_Amount = Quantity * Unit_Price`.
- Craft Source: your "customers" are your B2B buyers; your "inventory" is your warehouse stock.
- Craft Paper: finished goods and raw materials can both go in `export_inventory` (see how we `UNION ALL` products and materials).

## 4. Copy the sync script
1. Copy the script that matches YOUR database (`send_to_warehouse.py` for PostgreSQL, `send_to_warehouse_mysql.py` for MySQL) into your project. It does not change.
2. Copy `config.py` settings: `DB_CONFIG` (your database), `WAREHOUSE_DB_CONFIG` (the Superadmin's Supabase: host, user, password, port 5432 Session pooler), and `ORG_ID` (your id).
   MySQL users also run: `pip install mysql-connector-python psycopg2-binary`.
3. Run the script (`python etl/send_to_warehouse.py`, or `..._mysql.py`).

Expected output:
```
Sending CRAFT_PAPER data to the warehouse...
  dw_customer       5 new/changed row(s) sent
  dw_inventory     12 new/changed row(s) sent
  dw_sales         30 new/changed row(s) sent
Done.
```
Run it again: it should say `0 new/changed`. That means it works.

## Checklist before the presentation
- [ ] `SELECT * FROM export_sales;` in my database shows rows with the right columns
- [ ] `updated_at` changes when I edit a row (test in Workbench)
- [ ] the sync script runs without errors
- [ ] `SELECT * FROM dw_sales WHERE organization_id = 'MY_ID';` in the warehouse's Supabase SQL Editor shows my rows

## Where to add "Transform" rules
Open `transform()` in `send_to_warehouse.py`. Example: Craft Source and Craft Paper may use different units
(`pcs` vs `pc`, `kg` vs `g`). Convert them to one standard there, before the data is loaded.
