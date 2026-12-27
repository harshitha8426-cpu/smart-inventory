import os

os.environ["DATABASE_URL"] = "sqlite:///./test_stockflow.db"

from fastapi.testclient import TestClient

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.main import app
from app.models.models import Role, User, Warehouse


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.add(User(
        name="Test Admin",
        email="admin@example.com",
        password_hash=hash_password("Admin123!"),
        role=Role.ADMIN,
    ))
    db.add(Warehouse(name="Main", location="Head office"))
    db.commit()
    db.close()


def login():
    response = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "Admin123!"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_login_rejects_bad_password():
    response = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "wrong"})
    assert response.status_code == 401


def test_product_crud_contract():
    headers = login()
    response = client.post("/api/products", headers=headers, json={
        "sku": "SKU-001",
        "name": "Wireless Mouse",
        "unit": "unit",
        "price": "29.99",
        "reorder_point": 5,
        "reorder_quantity": 20,
    })
    assert response.status_code == 200
    assert response.json()["sku"] == "SKU-001"

    listed = client.get("/api/products?q=mouse", headers=headers)
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_negative_stock_is_rejected():
    headers = login()
    product = client.post("/api/products", headers=headers, json={
        "sku": "SKU-002",
        "name": "Laptop",
        "price": "899.00",
    }).json()
    response = client.post("/api/stock/adjust", headers=headers, json={
        "product_id": product["id"],
        "warehouse_id": 1,
        "quantity_delta": -1,
        "reason": "Testing insufficient stock",
    })
    assert response.status_code == 400
    assert "negative stock" in response.json()["detail"]
