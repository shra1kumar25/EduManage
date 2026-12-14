
def register_user(client):
    return client.post(
        "/auth/signup",
        json={
            "name": "Test Admin",
            "email": "testadmin@example.com",
            "password": "Test@12345"
        }
    )


def test_signup_success(client):
    response = register_user(client)

    assert response.status_code == 201
    assert response.json()["message"] == "User registered successfully"


def test_duplicate_signup(client):
    register_user(client)

    response = register_user(client)

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"


def test_login_success(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "email": "testadmin@example.com",
            "password": "Test@12345"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"
    assert "edumanage_session" in response.cookies


def test_login_invalid_password(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "email": "testadmin@example.com",
            "password": "Wrong@12345"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_session_and_logout(client):
    register_user(client)

    login_response = client.post(
        "/auth/login",
        json={
            "email": "testadmin@example.com",
            "password": "Test@12345"
        }
    )

    assert login_response.status_code == 200

    # Verify authenticated session
    me_response = client.get("/auth/me")

    assert me_response.status_code == 200
    assert me_response.json()["authenticated"] is True

    # Logout
    logout_response = client.post("/auth/logout")

    assert logout_response.status_code == 200
    assert logout_response.json()["message"] == "Logout successful"

    # Verify session is invalidated
    me_after_logout = client.get("/auth/me")

    assert me_after_logout.status_code == 401
    assert me_after_logout.json()["detail"] == "Not authenticated"
