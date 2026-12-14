
import json
import os
from datetime import datetime, timezone

from celery_app import celery_app
from database import students_collection


REPORT_DIR = "/app/reports"


@celery_app.task(name="tasks.send_student_notification")
def send_student_notification(student_name, student_email):

    print("Processing student notification...")

    message = {
        "student_name": student_name,
        "student_email": student_email,
        "notification_status": "sent"
    }

    print(f"Notification sent to {student_email}")

    return message


@celery_app.task(name="tasks.generate_student_report")
def generate_student_report():

    print("Generating student report from MongoDB...")

    # Fetch actual student records
    student_records = list(students_collection.find())

    students = []

    for student in student_records:
        students.append({
            "student_id": str(student.get("_id", "")),
            "name": student.get("name"),
            "email": student.get("email"),
            "age": student.get("age"),
            "course": student.get("course"),
            "is_active": student.get("is_active", True)
        })

    # Calculate student statistics
    total_students = len(students)

    active_students = sum(
        1 for student in students
        if student["is_active"]
    )

    inactive_students = total_students - active_students

    # Create report data
    generated_at = datetime.now(timezone.utc)

    report = {
        "report_name": "EduManage Student Report",
        "generated_at": generated_at.isoformat(),
        "summary": {
            "total_students": total_students,
            "active_students": active_students,
            "inactive_students": inactive_students
        },
        "students": students
    }

    # Create reports directory if it doesn't exist
    os.makedirs(REPORT_DIR, exist_ok=True)

    # Generate unique report filename
    file_name = (
        f"student_report_{generated_at.strftime('%Y%m%d_%H%M%S_%f')}.json"
    )

    file_path = os.path.join(REPORT_DIR, file_name)

    # Save report as JSON
    with open(file_path, "w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=4, ensure_ascii=False)

    print(f"Student report saved: {file_name}")

    return {
        "report_name": report["report_name"],
        "status": "completed",
        "file_name": file_name,
        "report_location": f"reports/{file_name}",
        "summary": report["summary"]
    }

