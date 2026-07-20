"""Database models for the e-commerce app using SQLite."""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "shopwave.db")


def get_db():
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and seed sample data if the database is empty."""
    conn = get_db()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT,
            image_url TEXT
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            total REAL NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (product_id) REFERENCES products(id)
        );
    """)

    # Seed products only if table is empty
    count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0:
        products = [
            ("Wireless Headphones", "Electronics", 79.99, "Noise-cancelling Bluetooth headphones with 30h battery.", "/static/img/headphones.jpg"),
            ("Mechanical Keyboard", "Electronics", 129.99, "RGB mechanical keyboard with Cherry MX switches.", "/static/img/keyboard.jpg"),
            ("Cotton T-Shirt", "Clothing", 24.99, "Premium 100% organic cotton t-shirt.", "/static/img/tshirt.jpg"),
            ("Running Shoes", "Clothing", 89.99, "Lightweight running shoes with cushioned sole.", "/static/img/shoes.jpg"),
            ("Coffee Maker", "Home", 49.99, "12-cup programmable drip coffee maker.", "/static/img/coffee.jpg"),
            ("Backpack", "Accessories", 59.99, "Waterproof laptop backpack, 25L capacity.", "/static/img/backpack.jpg"),
            ("Smart Watch", "Electronics", 199.99, "Fitness tracker with heart-rate monitor and GPS.", "/static/img/watch.jpg"),
            ("Desk Lamp", "Home", 34.99, "LED desk lamp with adjustable brightness and USB port.", "/static/img/lamp.jpg"),
        ]
        cur.executemany(
            "INSERT INTO products (name, category, price, description, image_url) VALUES (?, ?, ?, ?, ?)",
            products,
        )

    conn.commit()
    conn.close()


def get_products(category=None):
    """Fetch all products, optionally filtered by category."""
    conn = get_db()
    if category and category != "all":
        rows = conn.execute(
            "SELECT * FROM products WHERE category = ? ORDER BY name", (category,)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM products ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_product(product_id):
    """Fetch a single product by id."""
    conn = get_db()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_categories():
    """Return the list of distinct categories."""
    conn = get_db()
    rows = conn.execute("SELECT DISTINCT category FROM products ORDER BY category").fetchall()
    conn.close()
    return [r["category"] for r in rows]


def place_order(customer_name, cart_items):
    """Save an order and its items. Returns the order id."""
    conn = get_db()
    total = sum(item["price"] * item["qty"] for item in cart_items)
    cur = conn.execute(
        "INSERT INTO orders (customer_name, total) VALUES (?, ?)",
        (customer_name, total),
    )
    order_id = cur.lastrowid
    for item in cart_items:
        conn.execute(
            "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)",
            (order_id, item["id"], item["qty"], item["price"]),
        )
    conn.commit()
    conn.close()
    return order_id
