import json
import sys
import os

# Ensure the app module is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from app import app


@pytest.fixture
def client():
    """Flask test client."""
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "test-secret"
    with app.test_client() as client:
        with app.app_context():
            yield client


# ---------------------------------------------------------------------------
# Home / Product listing
# ---------------------------------------------------------------------------

class TestHomePage:
    def test_home_returns_200(self, client):
        resp = client.get("/")
        assert resp.status_code == 200

    def test_home_contains_products(self, client):
        resp = client.get("/")
        html = resp.data.decode()
        assert "Products" in html
        assert "Wireless Headphones" in html or "Mechanical Keyboard" in html

    def test_home_filter_by_category(self, client):
        resp = client.get("/?category=Electronics")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Wireless Headphones" in html
        assert "Cotton T-Shirt" not in html  # Clothing item shouldn't appear

    def test_invalid_category_returns_all(self, client):
        resp = client.get("/?category=UnknownCat")
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# Product detail
# ---------------------------------------------------------------------------

class TestProductDetail:
    def test_existing_product(self, client):
        resp = client.get("/product/1")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Wireless Headphones" in html

    def test_nonexistent_product_returns_404(self, client):
        resp = client.get("/product/9999")
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Cart API
# ---------------------------------------------------------------------------

class TestCartAPI:
    def test_add_item(self, client):
        resp = client.post(
            "/api/cart/add",
            data=json.dumps({"product_id": 1, "qty": 2}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["cart_count"] >= 2

    def test_add_invalid_product(self, client):
        resp = client.post(
            "/api/cart/add",
            data=json.dumps({"product_id": 9999, "qty": 1}),
            content_type="application/json",
        )
        assert resp.status_code == 404

    def test_update_qty(self, client):
        # First add
        client.post(
            "/api/cart/add",
            data=json.dumps({"product_id": 2, "qty": 1}),
            content_type="application/json",
        )
        # Then update
        resp = client.post(
            "/api/cart/update",
            data=json.dumps({"product_id": 2, "qty": 5}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert resp.status_code == 200
        assert data["cart_count"] >= 5

    def test_remove_item(self, client):
        # Add item
        client.post(
            "/api/cart/add",
            data=json.dumps({"product_id": 3, "qty": 1}),
            content_type="application/json",
        )
        # Remove it
        resp = client.post(
            "/api/cart/update",
            data=json.dumps({"product_id": 3, "qty": 0}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# Cart page
# ---------------------------------------------------------------------------

class TestCartPage:
    def test_cart_page_loads(self, client):
        resp = client.get("/cart")
        assert resp.status_code == 200

    def test_empty_cart_shows_message(self, client):
        resp = client.get("/cart")
        html = resp.data.decode()
        assert "empty" in html.lower()


# ---------------------------------------------------------------------------
# Checkout
# ---------------------------------------------------------------------------

class TestCheckout:
    def test_checkout_page_without_cart_redirects(self, client):
        resp = client.get("/checkout", follow_redirects=False)
        assert resp.status_code == 302

    def test_checkout_with_cart(self, client):
        # Add item first
        client.post(
            "/api/cart/add",
            data=json.dumps({"product_id": 1, "qty": 1}),
            content_type="application/json",
        )
        resp = client.get("/checkout")
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Order Summary" in html

    def test_place_order(self, client):
        # Add item
        client.post(
            "/api/cart/add",
            data=json.dumps({"product_id": 1, "qty": 1}),
            content_type="application/json",
        )
        resp = client.post(
            "/checkout",
            data={"name": "Test User", "address": "123 Test St", "email": "test@test.com"},
            follow_redirects=False,
        )
        assert resp.status_code == 200
        html = resp.data.decode()
        assert "Order Confirmed" in html or "order" in html.lower()


# ---------------------------------------------------------------------------
# Chatbot API
# ---------------------------------------------------------------------------

class TestChatbot:
    def test_greeting(self, client):
        resp = client.post(
            "/api/chat",
            data=json.dumps({"message": "hello"}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert "hello" in data["reply"].lower()

    def test_shipping_question(self, client):
        resp = client.post(
            "/api/chat",
            data=json.dumps({"message": "What about shipping?"}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert "shipping" in data["reply"].lower() or "business" in data["reply"].lower()

    def test_returns_question(self, client):
        resp = client.post(
            "/api/chat",
            data=json.dumps({"message": "How do I return an item?"}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert "return" in data["reply"].lower()

    def test_payment_question(self, client):
        resp = client.post(
            "/api/chat",
            data=json.dumps({"message": "What payment methods do you accept?"}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert "visa" in data["reply"].lower() or "paypal" in data["reply"].lower()

    def test_empty_message(self, client):
        resp = client.post(
            "/api/chat",
            data=json.dumps({"message": ""}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert data["reply"]

    def test_unknown_message_fallback(self, client):
        resp = client.post(
            "/api/chat",
            data=json.dumps({"message": "asdfxyz123"}),
            content_type="application/json",
        )
        data = resp.get_json()
        assert data["reply"]


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class TestModels:
    def test_get_categories(self):
        from models import get_categories
        cats = get_categories()
        assert "Electronics" in cats
        assert "Clothing" in cats

    def test_get_product_by_id(self):
        from models import get_product
        p = get_product(1)
        assert p is not None
        assert p["name"] == "Wireless Headphones"
        assert p["price"] == 79.99

    def test_get_nonexistent_product(self):
        from models import get_product
        p = get_product(9999)
        assert p is None
