from celery import Celery
from celery.schedules import crontab
from app.config import settings

celery_app = Celery(
    "flight_monitor",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

celery_app.conf.beat_schedule = {
    "monitor-all-routes": {
        "task": "app.workers.tasks.monitor_all_routes",
        "schedule": crontab(minute=f"*/{settings.MONITOR_INTERVAL_MINUTES}"),
    },
}
