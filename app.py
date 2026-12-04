# ------------------------------------------------------------
# app.py  -  starts the website. Run:  python app.py
# ------------------------------------------------------------
from flask import Flask, session
import config
from customer_routes import customer      # customer pages  ( / , /shop , /cart ... )
from admin_routes import admin            # admin pages     ( /admin/... )

# Static files (CSS/JS) live in public/static. Vercel serves everything in public/ itself;
# this line makes plain `python app.py` serve them from the same place.
app = Flask(__name__, static_folder="public/static")
app.secret_key = config.SECRET_KEY
app.register_blueprint(customer)
app.register_blueprint(admin, url_prefix="/admin")


@app.template_filter("peso")
def peso(value):
    """Show a number as pesos:  18500 -> PHP 18,500.00"""
    return "₱{:,.2f}".format(value or 0)


@app.template_filter("dt")
def dt(value, fmt="%b %d, %Y"):
    """Show a date/datetime nicely:  2025-03-18 -> Mar 18, 2025"""
    return value.strftime(fmt) if value else ""


@app.context_processor
def inject_into_every_template():
    """Variables every HTML page can use."""
    cart = session.get("cart", {})
    return {
        "store_name": config.STORE_NAME,
        "cart_count": sum(cart.values()),
        "customer_name": session.get("customer_name"),
        "admin_name": session.get("admin_name"),
    }


if __name__ == "__main__":
    app.run(debug=True)
