import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# Use an in-memory SQLite DB for tests
TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

Base.metadata.create_all(bind=engine)

client = TestClient(app)


# ── Helpers ───────────────────────────────────────────────────────────────────

def create_user_and_login():
    client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    response = client.post("/auth/login", data={
        "username": "testuser",
        "password": "secret123"
    })
    return response.json()["access_token"]


# ── Auth Tests ────────────────────────────────────────────────────────────────

def test_register_user():
    response = client.post("/auth/register", json={
        "username": "newuser",
        "email": "new@example.com",
        "password": "mypassword"
    })
    assert response.status_code == 201
    assert response.json()["username"] == "newuser"


def test_login_user():
    client.post("/auth/register", json={
        "username": "loginuser",
        "email": "login@example.com",
        "password": "pass1234"
    })
    response = client.post("/auth/login", data={
        "username": "loginuser",
        "password": "pass1234"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password():
    response = client.post("/auth/login", data={
        "username": "loginuser",
        "password": "wrongpass"
    })
    assert response.status_code == 401


# ── Product Tests ─────────────────────────────────────────────────────────────

def test_create_product():
    token = create_user_and_login()
    response = client.post("/products/", json={
        "name": "Laptop",
        "description": "A powerful laptop",
        "price": 999.99,
        "stock": 10,
        "category": "Electronics"
    }, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    assert response.json()["name"] == "Laptop"


def test_get_products():
    response = client.get("/products/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_product_unauthorized():
    response = client.post("/products/", json={
        "name": "Unauthorized Product",
        "price": 10.0,
        "stock": 5
    })
    assert response.status_code == 401
