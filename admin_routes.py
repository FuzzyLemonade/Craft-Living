# ------------------------------------------------------------
# admin_routes.py  -  every page an ADMIN (store staff) sees.  All URLs start with /admin
# Same pattern as customer_routes.py:  URL -> function -> database -> HTML file
# ------------------------------------------------------------
from datetime import date
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import check_password_hash
import config
from db import query, execute, get_connection

admin = Blueprint("admin", __name__)


def admin_required(view):
    """Put @admin_required above a route to make it admin-only."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("admin.login"))
        return view(*args, **kwargs)
    return wrapper


# ====================== LOGIN ======================
@admin.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = query("SELECT * FROM admins WHERE email = %s", (email,), one=True)
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            session["admin_id"] = user["admin_id"]
            session["admin_name"] = user["name"]
            return redirect(url_for("admin.dashboard"))
        flash("Wrong email or password.", "error")
    return render_template("admin/login.html")


@admin.route("/logout")
def logout():
    session.pop("admin_id", None)
    session.pop("admin_name", None)
    return redirect(url_for("admin.login"))


# ====================== DASHBOARD ======================
@admin.route("/")
@admin_required
def dashboard():
    month_start = date.today().replace(day=1)
    stats = {
        "sales_month": query("""SELECT COALESCE(SUM(total_amount), 0) AS n FROM orders
                                WHERE status != 'Cancelled' AND order_date >= %s""", (month_start,), one=True)["n"],
        "orders_total": query("SELECT COUNT(*) AS n FROM orders", one=True)["n"],
        "orders_pending": query("SELECT COUNT(*) AS n FROM orders WHERE status = 'Pending'", one=True)["n"],
        "customers": query("SELECT COUNT(*) AS n FROM customers", one=True)["n"],
    }
    low_products = query("SELECT name, stock AS qty, reorder_level FROM products WHERE stock <= reorder_level ORDER BY stock")
    low_materials = query("SELECT name, quantity AS qty, reorder_level FROM materials WHERE quantity <= reorder_level ORDER BY quantity")
    recent = query("""SELECT o.*, c.name AS customer_name FROM orders o
                      JOIN customers c ON c.customer_id = o.customer_id
                      ORDER BY o.order_date DESC LIMIT 5""")
    return render_template("admin/dashboard.html", stats=stats, recent=recent,
                           low_items=low_products + low_materials)


# ====================== PRODUCTS (Create / Read / Update / Delete) ======================
@admin.route("/products")
@admin_required
def products():
    q = request.args.get("q", "").strip()
    if q:
        rows = query("SELECT * FROM products WHERE name ILIKE %s OR category ILIKE %s ORDER BY product_id DESC",
                     (f"%{q}%", f"%{q}%"))
    else:
        rows = query("SELECT * FROM products ORDER BY product_id DESC")
    return render_template("admin/products.html", products=rows, q=q)


def read_product_form():
    """Read the product form. Returns (values, error_message)."""
    f = request.form
    values = {
        "name": f.get("name", "").strip(),
        "category": f.get("category", ""),
        "description": f.get("description", "").strip(),
        "image_url": f.get("image_url", "").strip(),
        "is_new": 1 if f.get("is_new") else 0,
        "is_active": 1 if f.get("is_active") else 0,
    }
    try:
        values["price"] = float(f.get("price", ""))
        values["stock"] = int(f.get("stock") or 0)
        values["reorder_level"] = int(f.get("reorder_level") or 0)
        values["sale_price"] = float(f["sale_price"]) if f.get("sale_price", "").strip() else None
    except ValueError:
        return values, "Price, sale price, stock and reorder level must be numbers."

    if not values["name"] or values["category"] not in config.CATEGORIES:
        return values, "Please enter a name and choose a category."
    if values["price"] <= 0:
        return values, "Price must be greater than zero."
    if values["sale_price"] is not None and not (0 < values["sale_price"] < values["price"]):
        return values, "Sale price must be lower than the normal price."
    if values["stock"] < 0 or values["reorder_level"] < 0:
        return values, "Stock cannot be negative."
    return values, None


@admin.route("/products/new", methods=["GET", "POST"])
@admin_required
def product_new():
    if request.method == "POST":
        v, error = read_product_form()
        if error:
            flash(error, "error")
            return render_template("admin/product_form.html", p=v, categories=config.CATEGORIES, is_edit=False)
        execute("""INSERT INTO products (name, category, description, price, sale_price, image_url, stock,
                                         reorder_level, is_new, is_active)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (v["name"], v["category"], v["description"], v["price"], v["sale_price"], v["image_url"],
                 v["stock"], v["reorder_level"], v["is_new"], v["is_active"]))
        flash("Product added.", "success")
        return redirect(url_for("admin.products"))
    blank = {"name": "", "category": "", "description": "", "price": "", "sale_price": None, "image_url": "",
             "stock": 0, "reorder_level": 5, "is_new": 0, "is_active": 1}
    return render_template("admin/product_form.html", p=blank, categories=config.CATEGORIES, is_edit=False)


@admin.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def product_edit(product_id):
    p = query("SELECT * FROM products WHERE product_id = %s", (product_id,), one=True)
    if p is None:
        abort(404)
    if request.method == "POST":
        v, error = read_product_form()
        if error:
            flash(error, "error")
            v["product_id"] = product_id
            return render_template("admin/product_form.html", p=v, categories=config.CATEGORIES, is_edit=True)
        execute("""UPDATE products SET name=%s, category=%s, description=%s, price=%s, sale_price=%s,
                          image_url=%s, stock=%s, reorder_level=%s, is_new=%s, is_active=%s
                   WHERE product_id=%s""",
                (v["name"], v["category"], v["description"], v["price"], v["sale_price"], v["image_url"],
                 v["stock"], v["reorder_level"], v["is_new"], v["is_active"], product_id))
        flash("Product saved.", "success")
        return redirect(url_for("admin.products"))
    return render_template("admin/product_form.html", p=p, categories=config.CATEGORIES, is_edit=True)


@admin.route("/products/<int:product_id>/delete", methods=["POST"])
@admin_required
def product_delete(product_id):
    used = query("SELECT COUNT(*) AS n FROM order_items WHERE product_id = %s", (product_id,), one=True)["n"]
    if used:
        # Past orders point to this product, so deleting it would break them. Hide it instead.
        execute("UPDATE products SET is_active = 0 WHERE product_id = %s", (product_id,))
        flash("This product is in past orders, so it was hidden from the shop instead of deleted.", "success")
    else:
        execute("DELETE FROM products WHERE product_id = %s", (product_id,))
        flash("Product deleted.", "success")
    return redirect(url_for("admin.products"))


# ====================== ORDERS ======================
@admin.route("/orders")
@admin_required
def orders():
    status = request.args.get("status", "")
    sql = """SELECT o.*, c.name AS customer_name FROM orders o
             JOIN customers c ON c.customer_id = o.customer_id"""
    params = []
    if status in config.ORDER_STATUSES:
        sql += " WHERE o.status = %s"
        params.append(status)
    sql += " ORDER BY o.order_date DESC"
    return render_template("admin/orders.html", orders=query(sql, params), status=status,
                           statuses=config.ORDER_STATUSES)


@admin.route("/orders/<int:order_id>")
@admin_required
def order_detail(order_id):
    order = query("""SELECT o.*, c.name AS customer_name, c.email, c.phone FROM orders o
                     JOIN customers c ON c.customer_id = o.customer_id WHERE o.order_id = %s""",
                  (order_id,), one=True)
    if order is None:
        abort(404)
    items = query("""SELECT i.*, p.name FROM order_items i
                     JOIN products p ON p.product_id = i.product_id WHERE i.order_id = %s""", (order_id,))
    for item in items:
        item["line_total"] = item["quantity"] * item["unit_price"]
    return render_template("admin/order_detail.html", order=order, items=items, statuses=config.ORDER_STATUSES,
                           is_final=order["status"] in ("Delivered", "Cancelled"))


@admin.route("/orders/<int:order_id>/status", methods=["POST"])
@admin_required
def order_status(order_id):
    new_status = request.form.get("status", "")
    order = query("SELECT status FROM orders WHERE order_id = %s", (order_id,), one=True)
    if order is None or new_status not in config.ORDER_STATUSES:
        abort(400)
    if order["status"] in ("Delivered", "Cancelled"):
        flash("This order is already finished and cannot be changed.", "error")
        return redirect(url_for("admin.order_detail", order_id=order_id))

    conn = get_connection()
    cursor = conn.cursor()
    try:
        if new_status == "Cancelled":
            # Put the stock back
            cursor.execute("SELECT product_id, quantity FROM order_items WHERE order_id = %s", (order_id,))
            for item in cursor.fetchall():
                cursor.execute("UPDATE products SET stock = stock + %s WHERE product_id = %s",
                               (item["quantity"], item["product_id"]))
        cursor.execute("UPDATE orders SET status = %s WHERE order_id = %s", (new_status, order_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    flash(f"Order #{order_id} is now {new_status}.", "success")
    return redirect(url_for("admin.order_detail", order_id=order_id))


@admin.route("/orders/<int:order_id>/paid", methods=["POST"])
@admin_required
def order_paid(order_id):
    execute("UPDATE orders SET payment_status = 'Paid' WHERE order_id = %s AND status != 'Cancelled'", (order_id,))
    flash(f"Order #{order_id} marked as paid.", "success")
    return redirect(url_for("admin.order_detail", order_id=order_id))


# ====================== CUSTOMERS ======================
@admin.route("/customers")
@admin_required
def customers():
    q = request.args.get("q", "").strip()
    sql = """SELECT c.*, COUNT(o.order_id) AS order_count, COALESCE(SUM(o.total_amount), 0) AS total_spent
             FROM customers c
             LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status != 'Cancelled'"""
    params = []
    if q:
        sql += " WHERE c.name ILIKE %s OR c.email ILIKE %s"
        params += [f"%{q}%", f"%{q}%"]
    sql += " GROUP BY c.customer_id ORDER BY c.customer_id DESC"
    return render_template("admin/customers.html", customers=query(sql, params), q=q)


# ====================== INVENTORY (finished products + raw materials) ======================
@admin.route("/inventory")
@admin_required
def inventory():
    products = query("SELECT product_id, name, category, stock, reorder_level FROM products ORDER BY stock")
    materials = query("SELECT * FROM materials ORDER BY quantity")
    return render_template("admin/inventory.html", products=products, materials=materials)


@admin.route("/inventory/product/<int:product_id>", methods=["POST"])
@admin_required
def inventory_product(product_id):
    try:
        qty = int(request.form["quantity"])
        if qty < 0:
            raise ValueError
    except (KeyError, ValueError):
        flash("Enter a quantity of 0 or more.", "error")
        return redirect(url_for("admin.inventory"))
    execute("UPDATE products SET stock = %s WHERE product_id = %s", (qty, product_id))
    flash("Stock updated.", "success")
    return redirect(url_for("admin.inventory"))


@admin.route("/inventory/material/<int:material_id>", methods=["POST"])
@admin_required
def inventory_material(material_id):
    try:
        qty = int(request.form["quantity"])
        if qty < 0:
            raise ValueError
    except (KeyError, ValueError):
        flash("Enter a quantity of 0 or more.", "error")
        return redirect(url_for("admin.inventory"))
    execute("UPDATE materials SET quantity = %s WHERE material_id = %s", (qty, material_id))
    flash("Stock updated.", "success")
    return redirect(url_for("admin.inventory"))


@admin.route("/inventory/material/new", methods=["POST"])
@admin_required
def material_new():
    name = request.form.get("name", "").strip()
    unit = request.form.get("unit", "").strip()
    try:
        qty = int(request.form.get("quantity") or 0)
        reorder = int(request.form.get("reorder_level") or 0)
    except ValueError:
        qty = reorder = -1
    if not name or not unit or qty < 0 or reorder < 0:
        flash("Enter a name, a unit and valid numbers.", "error")
    else:
        execute("INSERT INTO materials (name, unit, quantity, reorder_level) VALUES (%s, %s, %s, %s)",
                (name, unit, qty, reorder))
        flash("Material added.", "success")
    return redirect(url_for("admin.inventory"))
