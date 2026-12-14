
from bson import ObjectId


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
    response = create_student(client)

    assert response.status_code == 201
    assert response.json()["message"] == "Student created successfully"
    assert "student_id" in response.json()


def test_get_all_students(client):
    create_response = create_student(client)

    assert create_response.status_code == 201

    response = client.get("/students")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Rahul Kumar"


def test_get_student_by_id(client):
    create_response = create_student(client)

    assert create_response.status_code == 201

    student_id = create_response.json()["student_id"]

    response = client.get(f"/students/{student_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Rahul Kumar"


def test_invalid_student_id(client):
    response = client.get("/students/invalid-id")

    assert response.status_code == 400


def test_student_not_found(client):
    student_id = str(ObjectId())

    response = client.get(f"/students/{student_id}")

    assert response.status_code == 404
