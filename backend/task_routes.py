
from fastapi import APIRouter
from pydantic import BaseModel, EmailStr

from celery_app import celery_app
from tasks import (
    send_student_notification,
    generate_student_report
)

router = APIRouter(prefix="/tasks", tags=["Background Tasks"])


class StudentNotificationRequest(BaseModel):
    student_name: str
    student_email: EmailStr


@router.post("/student-notification")
def queue_student_notification(
    request: StudentNotificationRequest
):
    task = send_student_notification.delay(
        request.student_name,
        str(request.student_email)
    )

    return {
        "message": "Student notification queued successfully",
        "task_id": task.id,
        "status": "queued"
    }


@router.post("/student-report")
def queue_student_report():
    task = generate_student_report.delay()

    return {
        "message": "Student report queued successfully",
        "task_id": task.id,
        "status": "queued"
    }


@router.get("/{task_id}")
def get_task_status(task_id: str):

    task = celery_app.AsyncResult(task_id)

    response = {
        "task_id": task_id,
        "status": task.status
    }

    if task.successful():
        response["result"] = task.result

    elif task.failed():
        response["error"] = str(task.result)

    return response
