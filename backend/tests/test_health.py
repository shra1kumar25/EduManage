
def test_home_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "Running"


def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_unauthenticated_session(client):

    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
