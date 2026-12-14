
from types import SimpleNamespace

import task_routes


def test_student_notification_queued(client, monkeypatch):
    def mock_delay(name, email):
        assert name == "Rahul Kumar"
        assert email == "rahul@example.com"
        return SimpleNamespace(id="notification-task-123")

    monkeypatch.setattr(
        task_routes.send_student_notification,
        "delay",
        mock_delay
    )

    response = client.post(
        "/tasks/student-notification",
        json={
            "student_name": "Rahul Kumar",
            "student_email": "rahul@example.com"
        }
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Student notification queued successfully",
        "task_id": "notification-task-123",
        "status": "queued"
    }


def test_student_report_queued(client, monkeypatch):
    def mock_delay():
        return SimpleNamespace(id="report-task-123")

    monkeypatch.setattr(
        task_routes.generate_student_report,
        "delay",
        mock_delay
    )

    response = client.post("/tasks/student-report")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Student report queued successfully",
        "task_id": "report-task-123",
        "status": "queued"
    }


def test_task_status_success(client, monkeypatch):
    mock_task = SimpleNamespace(
        id="task-123",
        status="SUCCESS",
        result={
            "notification_status": "sent"
        },
        successful=lambda: True,
        failed=lambda: False
    )

    monkeypatch.setattr(
        task_routes.celery_app,
        "AsyncResult",
        lambda task_id: mock_task
    )

    response = client.get("/tasks/task-123")

    assert response.status_code == 200
    assert response.json() == {
        "task_id": "task-123",
        "status": "SUCCESS",
        "result": {
            "notification_status": "sent"
        }
    }


def test_task_status_pending(client, monkeypatch):
    mock_task = SimpleNamespace(
        status="PENDING",
        successful=lambda: False,
        failed=lambda: False
    )

    monkeypatch.setattr(
        task_routes.celery_app,
        "AsyncResult",
        lambda task_id: mock_task
    )

    response = client.get("/tasks/task-123")

    assert response.status_code == 200
    assert response.json() == {
        "task_id": "task-123",
        "status": "PENDING"
    }


def test_task_status_failed(client, monkeypatch):
    mock_task = SimpleNamespace(
        status="FAILURE",
        result=Exception("Task execution failed"),
        successful=lambda: False,
        failed=lambda: True
    )

    monkeypatch.setattr(
        task_routes.celery_app,
        "AsyncResult",
        lambda task_id: mock_task
    )

    response = client.get("/tasks/task-123")

    assert response.status_code == 200
    assert response.json() == {
        "task_id": "task-123",
        "status": "FAILURE",
        "error": "Task execution failed"
    }

