
from celery_app import celery_app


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

    print("Generating student report...")

    report = {
        "report_name": "EduManage Student Report",
        "status": "completed",
        "message": "Student report generated successfully"
    }

    return report
