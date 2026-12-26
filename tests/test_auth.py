from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_signup_and_login_require_matching_credentials():
    email = f"auth-{uuid4().hex}@example.test"
    signup = client.post(
        "/auth/signup",
        json={"name": "Test Account", "email": email.upper(), "password": "safe-password-123"},
    )

    assert signup.status_code == 201
    account = signup.json()
    assert account["email"] == email
    assert account["name"] == "Test Account"
    assert "password" not in account
    assert account["access_token"]
    assert account["token_type"] == "bearer"

    login = client.post(
        "/auth/login",
        json={"email": email, "password": "safe-password-123"},
    )
    assert login.status_code == 200
    assert login.json()["id"] == account["id"]
    assert login.json()["access_token"]

    wrong_password = client.post(
        "/auth/login",
        json={"email": email, "password": "wrong-password"},
    )
    assert wrong_password.status_code == 401

    wrong_email = client.post(
        "/auth/login",
        json={"email": f"missing-{uuid4().hex}@example.test", "password": "safe-password-123"},
    )
    assert wrong_email.status_code == 401

    duplicate = client.post(
        "/auth/signup",
        json={"name": "Duplicate", "email": email, "password": "safe-password-123"},
    )
    assert duplicate.status_code == 409


def test_signup_rejects_invalid_email_and_short_password():
    invalid_email = client.post(
        "/auth/signup",
        json={"name": "Test Account", "email": "not-an-email", "password": "safe-password-123"},
    )
    short_password = client.post(
        "/auth/signup",
        json={"name": "Test Account", "email": f"short-{uuid4().hex}@example.test", "password": "tiny"},
    )

    assert invalid_email.status_code == 422
    assert short_password.status_code == 422


def test_demo_session_issues_bearer_token():
    response = client.post("/auth/demo")
    assert response.status_code == 200
    data = response.json()
    assert data["is_demo"] is True
    assert data["token_type"] == "bearer"
    assert data["access_token"]
