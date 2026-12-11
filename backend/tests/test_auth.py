from app.models.user import User
from sqlalchemy import select


def register(client, email="test@example.com"):
    return client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "StrongPass123!",
            "full_name": "Test User",
        },
    )


def test_register_user(client):
    response = register(client)

    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
    assert "hashed_password" not in response.json()


def test_duplicate_email_is_rejected(client):
    assert register(client).status_code == 201
    assert register(client).status_code == 409


def test_password_is_hashed(client):
    register(client)

    from app.api.deps import get_db

    db_generator = client.app.dependency_overrides[get_db]()
    db = next(db_generator)

    try:
        user = db.scalar(select(User).where(User.email == "test@example.com"))
        assert user is not None
        assert user.hashed_password != "StrongPass123!"
    finally:
        db_generator.close()


def test_login_returns_token(client):
    register(client)

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test@example.com",
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_wrong_password_is_rejected(client):
    register(client)

    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test@example.com",
            "password": "WrongPassword!",
        },
    )

    assert response.status_code == 401


def test_profile_requires_authentication(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_authenticated_profile(client):
    register(client)

    login = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test@example.com",
            "password": "StrongPass123!",
        },
    )

    token = login.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"
