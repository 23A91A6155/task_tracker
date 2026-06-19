def test_register_success(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "newuser@example.com", "password": "securepass"},
    )
    assert response.status_code == 201
    assert response.json()["message"] == "User registered successfully"


def test_register_duplicate_email(client, test_user):
    response = client.post(
        "/api/auth/register",
        json={"email": test_user["email"], "password": "anotherpass"},
    )
    assert response.status_code == 400


def test_register_invalid_email(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "not-an-email", "password": "securepass"},
    )
    assert response.status_code == 422


def test_login_success(client, test_user):
    response = client.post(
        "/api/auth/login",
        json={"email": test_user["email"], "password": test_user["password"]},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, test_user):
    response = client.post(
        "/api/auth/login",
        json={"email": test_user["email"], "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "password"},
    )
    assert response.status_code == 401


def test_get_me_authenticated(client, auth_headers):
    response = client.get("/api/users/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert data["is_active"] is True


def test_get_me_unauthenticated(client):
    response = client.get("/api/users/me")
    assert response.status_code == 401


def test_get_me_invalid_token(client):
    response = client.get(
        "/api/users/me", headers={"Authorization": "Bearer invalidtoken"}
    )
    assert response.status_code == 401
