
from bson import ObjectId
from database import users_collection


def create_authenticated_user(client):
    # Register user (public signup assigns professor by default)
    signup_response = client.post(
        "/auth/signup",
        json={
            "name": "Test Admin",
            "email": "admin@example.com",
            "password": "Admin@12345"
        }
    )

    assert signup_response.status_code == 201

    # Promote this test user to admin in the test database
    users_collection.update_one(
        {"email": "admin@example.com"},
        {"$set": {"role": "admin"}}
    )

    # Login with admin role
    login_response = client.post(
        "/auth/login",
        json={
            "email": "admin@example.com",
            "password": "Admin@12345"
        }
    )

    assert login_response.status_code == 200
    assert login_response.json()["user"]["role"] == "admin"
    assert "edumanage_session" in client.cookies


def create_student(client):
    return client.post(
        "/students",
        json={
            "name": "Rahul Kumar",
            "email": "rahul@example.com",
            "age": 22,
            "course": "Python Full Stack",
            "is_active": True
        }
    )


def test_create_student(client):
    create_authenticated_user(client)

    response = create_student(client)

    assert response.status_code == 201
    assert response.json()["message"] == "Student created successfully"
    assert "student_id" in response.json()


def test_get_all_students(client):
    create_authenticated_user(client)

    create_response = create_student(client)

    assert create_response.status_code == 201

    response = client.get("/students")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Rahul Kumar"


def test_get_student_by_id(client):
    create_authenticated_user(client)

    create_response = create_student(client)

    assert create_response.status_code == 201

    student_id = create_response.json()["student_id"]

    response = client.get(f"/students/{student_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul Kumar"


def test_invalid_student_id(client):
    create_authenticated_user(client)

    response = client.get("/students/invalid-id")

    assert response.status_code == 400


def test_student_not_found(client):
    create_authenticated_user(client)

    student_id = str(ObjectId())

    response = client.get(f"/students/{student_id}")

    assert response.status_code == 404
