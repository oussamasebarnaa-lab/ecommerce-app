"""ShopWave — Flask E-Commerce App with Chatbot."""

import json
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from models import init_db, get_products, get_product, get_categories, place_order
from chatbot import ShopBot

app = Flask(__name__)
app.secret_key = "shopwave-secret-key-change-in-production"

# Init database on startup
init_db()

# Create the chatbot instance
bot = ShopBot()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    """Landing page — show products with optional category filter."""
    category = request.args.get("category", "all")
    products = get_products(category)
    categories = get_categories()
    return render_template(
        "home.html",
        products=products,
        categories=categories,
        selected=category,
    )


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    """Single product detail page."""
    product = get_product(product_id)
    if not product:
        return "Product not found", 404
    return render_template("product.html", product=product)


@app.route("/cart")
def view_cart():
    """Show the cart page."""
    cart = session.get("cart", [])
    total = sum(item["price"] * item["qty"] for item in cart)
    return render_template("cart.html", cart=cart, total=total)


@app.route("/api/cart/add", methods=["POST"])
def add_to_cart():
    """API: add an item to the cart (session-based)."""
    data = request.get_json()
    product_id = data.get("product_id")
    qty = int(data.get("qty", 1))

    product = get_product(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    cart = session.get("cart", [])
    # Update qty if item already in cart
    for item in cart:
        if item["id"] == product_id:
            item["qty"] += qty
            break
    else:
        cart.append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "qty": qty,
        })

    session["cart"] = cart
    return jsonify({"cart_count": sum(i["qty"] for i in cart)})


@app.route("/api/cart/update", methods=["POST"])
def update_cart():
    """API: update item quantity or remove from cart."""
    data = request.get_json()
    product_id = data.get("product_id")
    qty = int(data.get("qty", 0))

    cart = session.get("cart", [])
    if qty <= 0:
        cart = [i for i in cart if i["id"] != product_id]
    else:
        for item in cart:
            if item["id"] == product_id:
                item["qty"] = qty
                break

    session["cart"] = cart
    total = sum(item["price"] * item["qty"] for item in cart)
    return jsonify({"cart_count": sum(i["qty"] for i in cart), "total": round(total, 2)})


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    """Checkout page and order submission."""
    cart = session.get("cart", [])
    if not cart:
        return redirect(url_for("home"))

    if request.method == "POST":
        name = request.form.get("name", "Guest")
        order_id = place_order(name, cart)
        session.pop("cart", None)
        return render_template("order_confirmed.html", order_id=order_id, name=name)

    total = sum(item["price"] * item["qty"] for item in cart)
    return render_template("checkout.html", cart=cart, total=total)


# ---------------------------------------------------------------------------
# Chatbot API
# ---------------------------------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():
    """Accept a user message and return the chatbot's reply."""
    data = request.get_json()
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"reply": "Please say something!"})
    reply = bot.respond(message)
    return jsonify({"reply": reply})


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
