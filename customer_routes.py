# ------------------------------------------------------------
# customer_routes.py  -  every page a CUSTOMER sees
#
# How a page works (same pattern everywhere):
#   1. browser asks for a URL           e.g.  /shop?q=sofa
#   2. the matching function below runs
#   3. it asks the database for data    query("SELECT ...")
#   4. it hands the data to an HTML file render_template("shop.html", ...)
# ------------------------------------------------------------
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
import config
from db import query, execute, get_connection

customer = Blueprint("customer", __name__)

# SQL piece reused by many queries: the price the customer really pays
PRODUCT_COLUMNS = "p.*, COALESCE(p.sale_price, p.price) AS final_price"


def login_required(view):
    """Put @login_required above a route to make it customers-only."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "customer_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("customer.login", next=request.path))
        return view(*args, **kwargs)
    return wrapper


# ====================== LANDING PAGE ======================
@customer.route("/")
def home():
    recommended = []
    title = "Best sellers"

    if "customer_id" in session:
        # Recommended = same categories you bought before, but things you have not bought yet
        cid = session["customer_id"]
        recommended = query(f"""
            SELECT {PRODUCT_COLUMNS} FROM products p
            WHERE p.is_active = 1 AND p.stock > 0
              AND p.category IN (SELECT p2.category FROM order_items i
                                 JOIN orders o ON o.order_id = i.order_id
                                 JOIN products p2 ON p2.product_id = i.product_id
                                 WHERE o.customer_id = %s)
              AND p.product_id NOT IN (SELECT i2.product_id FROM order_items i2
                                       JOIN orders o2 ON o2.order_id = i2.order_id
                                       WHERE o2.customer_id = %s)
            LIMIT 4""", (cid, cid))
        title = "Recommended for you"

    if not recommended:
        # Guests (or nothing to recommend): show what sells the most
        title = "Best sellers"
        recommended = query(f"""
            SELECT {PRODUCT_COLUMNS}, COALESCE(SUM(i.quantity), 0) AS sold
            FROM products p LEFT JOIN order_items i ON i.product_id = p.product_id
            WHERE p.is_active = 1
            GROUP BY p.product_id
            ORDER BY sold DESC LIMIT 4""")

    new_products = query(f"SELECT {PRODUCT_COLUMNS} FROM products p WHERE p.is_active = 1 AND p.is_new = 1 LIMIT 4")
    sale_products = query(f"SELECT {PRODUCT_COLUMNS} FROM products p WHERE p.is_active = 1 AND p.sale_price IS NOT NULL LIMIT 4")
    return render_template("home.html", recommended=recommended, rec_title=title,
                           new_products=new_products, sale_products=sale_products,
                           categories=config.CATEGORIES)


# ====================== SHOP: SEARCH + FILTER + SORT ======================
SORT_OPTIONS = {          # key shown in the URL : (label on the page, SQL ORDER BY)
    "newest":     ("Newest",                "p.product_id DESC"),
    "price_low":  ("Price: low to high",    "final_price ASC"),
    "price_high": ("Price: high to low",    "final_price DESC"),
    "name":       ("Name: A to Z",          "p.name ASC"),
    "discount":   ("Biggest discount",      "(p.price - COALESCE(p.sale_price, p.price)) DESC"),
}


@customer.route("/shop")
def shop():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    sort = request.args.get("sort", "newest")
    only_sale = request.args.get("sale") == "1"
    only_new = request.args.get("new") == "1"
    if sort not in SORT_OPTIONS:
        sort = "newest"

    sql = f"SELECT {PRODUCT_COLUMNS} FROM products p WHERE p.is_active = 1"
    params = []
    if q:
        sql += " AND (p.name ILIKE %s OR p.description ILIKE %s)"
        params += [f"%{q}%", f"%{q}%"]
    if category:
        sql += " AND p.category = %s"
        params.append(category)
    if only_sale:
        sql += " AND p.sale_price IS NOT NULL"
    if only_new:
        sql += " AND p.is_new = 1"
    sql += " ORDER BY " + SORT_OPTIONS[sort][1]          # safe: only our own dictionary values

    products = query(sql, params)
    return render_template("shop.html", products=products, q=q, category=category, sort=sort,
                           only_sale=only_sale, only_new=only_new,
                           sort_options=SORT_OPTIONS, categories=config.CATEGORIES)


@customer.route("/product/<int:product_id>")
def product(product_id):
    p = query(f"SELECT {PRODUCT_COLUMNS} FROM products p WHERE p.product_id = %s AND p.is_active = 1",
              (product_id,), one=True)
    if p is None:
        abort(404)
    return render_template("product.html", p=p)


# ====================== CART (kept in the browser session) ======================
# session["cart"] looks like:  {"6": 1, "2": 3}   (product_id -> quantity)

def get_cart_items():
    """Turn the session cart into a list of products with quantity and subtotal."""
    cart = session.get("cart", {})
    if not cart:
        return [], 0
    ids = [int(pid) for pid in cart]
    placeholders = ",".join(["%s"] * len(ids))
    products = query(f"SELECT {PRODUCT_COLUMNS} FROM products p WHERE p.product_id IN ({placeholders})", ids)
    items, total = [], 0
    for p in products:
        qty = cart[str(p["product_id"])]
        p["qty"] = qty
        p["subtotal"] = p["final_price"] * qty
        total += p["subtotal"]
        items.append(p)
    return items, total


@customer.route("/cart")
def cart():
    items, subtotal = get_cart_items()
    return render_template("cart.html", items=items, subtotal=subtotal,
                           delivery_fee=config.DELIVERY_FEE if items else 0)


@customer.route("/cart/add", methods=["POST"])
def cart_add():
    product_id = request.form["product_id"]
    qty = max(1, int(request.form.get("qty", 1)))
    p = query("SELECT stock, name FROM products WHERE product_id = %s AND is_active = 1", (product_id,), one=True)
    if p is None:
        abort(404)
    cart = session.get("cart", {})
    new_qty = cart.get(product_id, 0) + qty
    if p["stock"] <= 0:
        flash(f"Sorry, {p['name']} is out of stock.", "error")
        return redirect(request.referrer or url_for("customer.shop"))
    if new_qty > p["stock"]:
        new_qty = p["stock"]
        flash(f"Only {p['stock']} of {p['name']} in stock.", "error")
    if new_qty > 0:
        cart[product_id] = new_qty
        session["cart"] = cart
        flash(f"{p['name']} added to your cart.", "success")
    return redirect(request.referrer or url_for("customer.cart"))


@customer.route("/cart/update", methods=["POST"])
def cart_update():
    cart = session.get("cart", {})
    product_id = request.form["product_id"]
    qty = int(request.form.get("qty", 0))
    if qty <= 0:
        cart.pop(product_id, None)
    else:
        p = query("SELECT stock FROM products WHERE product_id = %s", (product_id,), one=True)
        cart[product_id] = min(qty, p["stock"]) if p else qty
    session["cart"] = cart
    return redirect(url_for("customer.cart"))


# ====================== CHECKOUT + RECEIPT ======================
@customer.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    items, subtotal = get_cart_items()
    if not items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("customer.shop"))

    me = query("SELECT * FROM customers WHERE customer_id = %s", (session["customer_id"],), one=True)

    if request.method == "POST":
        address = request.form.get("address", "").strip()
        payment_method = request.form.get("payment_method", "")
        if not address or payment_method not in config.PAYMENT_METHODS:
            flash("Please enter a delivery address and choose a payment method.", "error")
            return render_template("checkout.html", items=items, subtotal=subtotal, me=me,
                                   delivery_fee=config.DELIVERY_FEE, methods=config.PAYMENT_METHODS)

        total = subtotal + config.DELIVERY_FEE
        # One transaction: either EVERYTHING is saved (order + items + stock) or NOTHING is.
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO orders (customer_id, payment_method, delivery_address, delivery_fee, total_amount)
                   VALUES (%s, %s, %s, %s, %s) RETURNING order_id""",
                (me["customer_id"], payment_method, address, config.DELIVERY_FEE, total))
            order_id = cursor.fetchone()["order_id"]       # PostgreSQL: RETURNING replaces lastrowid
            for item in items:
                # Take stock only if enough is left (this UPDATE changes 0 rows if there is not)
                cursor.execute("UPDATE products SET stock = stock - %s WHERE product_id = %s AND stock >= %s",
                               (item["qty"], item["product_id"], item["qty"]))
                if cursor.rowcount == 0:
                    raise ValueError(f"Sorry, {item['name']} is out of stock.")
                cursor.execute("""INSERT INTO order_items (order_id, product_id, quantity, unit_price)
                                  VALUES (%s, %s, %s, %s)""",
                               (order_id, item["product_id"], item["qty"], item["final_price"]))
            conn.commit()
        except ValueError as problem:
            conn.rollback()
            flash(str(problem), "error")
            return redirect(url_for("customer.cart"))
        finally:
            cursor.close()
            conn.close()

        session["cart"] = {}
        return redirect(url_for("customer.receipt", order_id=order_id, new=1))

    return render_template("checkout.html", items=items, subtotal=subtotal, me=me,
                           delivery_fee=config.DELIVERY_FEE, methods=config.PAYMENT_METHODS)


@customer.route("/receipt/<int:order_id>")
def receipt(order_id):
    order = query("""SELECT o.*, c.name AS customer_name, c.email FROM orders o
                     JOIN customers c ON c.customer_id = o.customer_id WHERE o.order_id = %s""",
                  (order_id,), one=True)
    if order is None:
        abort(404)
    # Only the owner of the order (or an admin) may see the receipt
    if "admin_id" not in session and session.get("customer_id") != order["customer_id"]:
        abort(403)
    items = query("""SELECT i.*, p.name FROM order_items i
                     JOIN products p ON p.product_id = i.product_id WHERE i.order_id = %s""", (order_id,))
    for item in items:
        item["line_total"] = item["quantity"] * item["unit_price"]
    return render_template("receipt.html", order=order, items=items,
                           subtotal=order["total_amount"] - order["delivery_fee"],
                           just_ordered=request.args.get("new") == "1")


@customer.route("/my-orders")
@login_required
def my_orders():
    orders = query("SELECT * FROM orders WHERE customer_id = %s ORDER BY order_date DESC",
                   (session["customer_id"],))
    for o in orders:
        o["items"] = query("""SELECT i.quantity, p.name FROM order_items i
                              JOIN products p ON p.product_id = i.product_id WHERE i.order_id = %s""",
                           (o["order_id"],))
    return render_template("my_orders.html", orders=orders)


# ====================== LOGIN / REGISTER / LOGOUT ======================
@customer.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        customer_type = request.form.get("customer_type", "Individual")

        if not name or not email or len(password) < 6:
            flash("Name, email and a password of at least 6 characters are required.", "error")
        elif query("SELECT customer_id FROM customers WHERE email = %s", (email,), one=True):
            flash("That email is already registered. Try logging in.", "error")
        else:
            new_id = execute("""INSERT INTO customers (customer_type, name, email, password_hash, phone, address)
                                VALUES (%s, %s, %s, %s, %s, %s)""",
                             (customer_type, name, email, generate_password_hash(password), phone, address),
                             returning="customer_id")
            session["customer_id"] = new_id
            session["customer_name"] = name
            flash("Welcome to Craft Living!", "success")
            return redirect(url_for("customer.home"))
    return render_template("register.html")


@customer.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = query("SELECT * FROM customers WHERE email = %s", (email,), one=True)
        if user and check_password_hash(user["password_hash"], password):
            session["customer_id"] = user["customer_id"]
            session["customer_name"] = user["name"]
            next_page = request.args.get("next", "")
            if not next_page.startswith("/"):          # only allow links inside our own site
                next_page = url_for("customer.home")
            return redirect(next_page)
        flash("Wrong email or password.", "error")
    return render_template("login.html")


@customer.route("/logout")
def logout():
    session.pop("customer_id", None)
    session.pop("customer_name", None)
    session.pop("cart", None)
    return redirect(url_for("customer.home"))
