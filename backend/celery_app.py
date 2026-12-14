
import os

from celery import Celery
from kombu import Queue

CELERY_BROKER_URL = os.getenv(
    "CELERY_BROKER_URL",
    "amqp://guest:guest@localhost:5672//"
)

CELERY_RESULT_BACKEND = os.getenv(
    "CELERY_RESULT_BACKEND",
    "redis://localhost:6379/1"
)

celery_app = Celery(
    "edumanage",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=["tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    result_expires=3600,

    # Default durable task queue
    task_default_queue="edumanage_tasks",
    task_default_exchange="edumanage",
    task_default_exchange_type="direct",
    task_default_routing_key="edumanage_tasks",
    task_queues=(
        Queue(
            "edumanage_tasks",
            durable=True,
            auto_delete=False
        ),
    ),

    # RabbitMQ 4 compatibility: remote-control queues
    control_queue_durable=True,
    control_queue_exclusive=False,
)

