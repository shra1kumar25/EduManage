
import json
from pathlib import Path
from types import SimpleNamespace

import task_routes
import tasks


# --------------------------------------------------
# 1. Test student notification task API
# --------------------------------------------------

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


# --------------------------------------------------
# 2. Test student report task API
# --------------------------------------------------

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


# --------------------------------------------------
# 3. Test successful task status
# --------------------------------------------------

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


# --------------------------------------------------
# 4. Test pending task status
# --------------------------------------------------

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


# --------------------------------------------------
# 5. Test failed task status
# --------------------------------------------------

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


# --------------------------------------------------
# 6. Test actual MongoDB student report generation
# --------------------------------------------------

def test_generate_student_report_with_students(
    monkeypatch,
    tmp_path
):
    mock_students = [
        {
            "_id": "student-1",
            "name": "Rahul Kumar",
            "email": "rahul@example.com",
            "age": 22,
            "course": "Python",
            "is_active": True
        },
        {
            "_id": "student-2",
            "name": "Priya Sharma",
            "email": "priya@example.com",
            "age": 23,
            "course": "React",
            "is_active": True
        },
        {
            "_id": "student-3",
            "name": "Arun Kumar",
            "email": "arun@example.com",
            "age": 24,
            "course": "Java",
            "is_active": False
        }
    ]

    monkeypatch.setattr(
        tasks,
        "students_collection",
        SimpleNamespace(find=lambda: mock_students)
    )

    monkeypatch.setattr(
        tasks,
        "REPORT_DIR",
        str(tmp_path)
    )

    result = tasks.generate_student_report.run()

    assert result["status"] == "completed"
    assert result["summary"] == {
        "total_students": 3,
        "active_students": 2,
        "inactive_students": 1
    }

    report_file = tmp_path / result["file_name"]

    assert report_file.exists()

    with open(report_file, encoding="utf-8") as file:
        report_data = json.load(file)

    assert report_data["report_name"] == "EduManage Student Report"
    assert len(report_data["students"]) == 3
    assert report_data["students"][0]["name"] == "Rahul Kumar"


# --------------------------------------------------
# 7. Test report generation with empty collection
# --------------------------------------------------

def test_generate_student_report_with_no_students(
    monkeypatch,
    tmp_path
):
    monkeypatch.setattr(
        tasks,
        "students_collection",
        SimpleNamespace(find=lambda: [])
    )

    monkeypatch.setattr(
        tasks,
        "REPORT_DIR",
        str(tmp_path)
    )

    result = tasks.generate_student_report.run()

    assert result["status"] == "completed"
    assert result["summary"] == {
        "total_students": 0,
        "active_students": 0,
        "inactive_students": 0
    }

    report_file = tmp_path / result["file_name"]

    assert report_file.exists()

    with open(report_file, encoding="utf-8") as file:
        report_data = json.load(file)

    assert report_data["students"] == []

