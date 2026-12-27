from datetime import date, timedelta

import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE_PATH": str(tmp_path / "retailinsights-test.db"),
        "CORS_ORIGIN": "http://localhost:5173",
    })
    with app.test_client() as test_client:
        yield test_client


def test_health_and_dashboard_return_analytics(client):
    assert client.get("/api/health").get_json()["status"] == "ok"
    response = client.get(
        f"/api/dashboard?start_date={(date.today() - timedelta(days=364)).isoformat()}"
        f"&end_date={date.today().isoformat()}"
    )
    assert response.status_code == 200
    result = response.get_json()
    assert result["summary"]["revenue"] > 0
    assert result["summary"]["orders"] > 0
    assert result["summary"]["customers"] == 20
    assert len(result["sales_trend"]) == 365


def test_product_crud_validation_and_search(client):
    payload = {
        "sku": "SKU-TEST-1", "name": "Test cup", "category": "Kitchen",
        "price": 20, "cost": 8, "stock": 6, "reorder_level": 2,
    }
    created = client.post("/api/products", json=payload)
    assert created.status_code == 201
    product_id = created.get_json()["id"]
    assert client.get("/api/products?search=SKU-TEST-1").get_json()["count"] == 1

    payload["stock"] = 9
    assert client.put(f"/api/products/{product_id}", json=payload).get_json()["stock"] == 9
    assert client.delete(f"/api/products/{product_id}").status_code == 200

    invalid = client.post("/api/products", json={**payload, "cost": 25})
    assert invalid.status_code == 400
    assert "Cost cannot be greater" in invalid.get_json()["error"]


def test_customer_email_validation_and_uniqueness(client):
    payload = {
        "first_name": "Taylor", "last_name": "Reed",
        "email": "taylor.reed@example.com", "city": "Austin",
    }
    created = client.post("/api/customers", json=payload)
    assert created.status_code == 201
    customer_id = created.get_json()["id"]
    duplicate = client.post("/api/customers", json={**payload, "email": payload["email"].upper()})
    assert duplicate.status_code == 409
    invalid = client.post("/api/customers", json={**payload, "email": "not-an-email"})
    assert invalid.status_code == 400
    updated = client.put(f"/api/customers/{customer_id}", json={**payload, "city": "Dallas"})
    assert updated.get_json()["city"] == "Dallas"
    assert client.delete(f"/api/customers/{customer_id}").status_code == 200


def test_sale_updates_inventory_and_cancel_restores_it(client):
    products = client.get("/api/products").get_json()["items"]
    product = next(item for item in products if item["stock"] >= 2)
    original_stock = product["stock"]
    customer = client.get("/api/customers").get_json()["items"][0]

    response = client.post("/api/sales", json={
        "customer_id": customer["id"],
        "order_date": date.today().isoformat(),
        "items": [{"product_id": product["id"], "quantity": 2}],
    })
    assert response.status_code == 201
    sale_id = response.get_json()["id"]
    refreshed = client.get(f"/api/products?search={product['sku']}").get_json()["items"][0]
    assert refreshed["stock"] == original_stock - 2

    assert client.patch(f"/api/sales/{sale_id}", json={"status": "cancelled"}).status_code == 200
    assert client.patch(f"/api/sales/{sale_id}", json={"status": "cancelled"}).status_code == 200
    refreshed = client.get(f"/api/products?search={product['sku']}").get_json()["items"][0]
    assert refreshed["stock"] == original_stock
    assert client.patch(f"/api/sales/{sale_id}", json={"status": "completed"}).status_code == 400


def test_sale_rejects_overstock_without_partial_changes(client):
    products = client.get("/api/products").get_json()["items"]
    product = min(products, key=lambda item: item["stock"])
    before_count = client.get("/api/sales").get_json()["count"]
    before_stock = product["stock"]
    response = client.post("/api/sales", json={
        "items": [
            {"product_id": product["id"], "quantity": before_stock},
            {"product_id": product["id"], "quantity": 1},
        ],
    })
    assert response.status_code == 400
    after_count = client.get("/api/sales").get_json()["count"]
    after_stock = client.get(f"/api/products?search={product['sku']}").get_json()["items"][0]["stock"]
    assert after_count == before_count
    assert after_stock == before_stock


def test_date_and_payload_errors_are_json(client):
    response = client.get("/api/dashboard?start_date=not-a-date")
    assert response.status_code == 400
    assert "error" in response.get_json()
    oldest = (date.today() - timedelta(days=365 * 20)).isoformat()
    today = date.today().isoformat()
    too_long = client.get(f"/api/dashboard?start_date={oldest}&end_date={today}")
    assert too_long.status_code == 400
    assert "cannot exceed" in too_long.get_json()["error"]
    response = client.post("/api/products", data="not json", content_type="text/plain")
    assert response.status_code == 400
    assert "error" in response.get_json()
