from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import User


def test_user_model_creation():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine)
    db = TestSession()

    user = User(
        username="testuser",
        hashed_password="fakehash",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.id is not None
    assert user.username == "testuser"
    assert user.hashed_password == "fakehash"
    assert user.is_active is True
    assert user.created_at is not None

    db.close()


from app.auth import get_password_hash, verify_password, create_access_token
from jose import jwt
from app.config import SECRET_KEY, ALGORITHM


def test_password_hashing():
    plain = "mypassword123"
    hashed = get_password_hash(plain)
    assert hashed != plain
    assert verify_password(plain, hashed) is True
    assert verify_password("wrongpassword", hashed) is False


def test_create_access_token():
    data = {"sub": "testuser"}
    token = create_access_token(data)
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == "testuser"
    assert "exp" in payload


import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    from app.main import app
    from app.database import Base, engine

    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def test_register_success(client):
    response = client.post(
        "/auth/register",
        json={"username": "newuser", "password": "password123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert "id" in data
    assert "created_at" in data


def test_register_duplicate_username(client):
    client.post("/auth/register", json={"username": "dupuser", "password": "pass1"})
    response = client.post(
        "/auth/register",
        json={"username": "dupuser", "password": "pass2"},
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_login_success(client):
    client.post("/auth/register", json={"username": "loginuser", "password": "pass123"})
    response = client.post(
        "/auth/login",
        json={"username": "loginuser", "password": "pass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json={"username": "wrongpw", "password": "pass123"})
    response = client.post(
        "/auth/login",
        json={"username": "wrongpw", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post(
        "/auth/login",
        json={"username": "nouser", "password": "pass123"},
    )
    assert response.status_code == 401


def test_get_me_success(client):
    client.post("/auth/register", json={"username": "meuser", "password": "pass123"})
    login_resp = client.post(
        "/auth/login",
        json={"username": "meuser", "password": "pass123"},
    )
    token = login_resp.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "meuser"
    assert data["is_active"] is True


def test_get_me_no_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_get_me_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalidtoken"},
    )
    assert response.status_code == 401
