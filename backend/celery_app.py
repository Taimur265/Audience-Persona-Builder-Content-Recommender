from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "audience_persona",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["backend.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=600,
    worker_prefetch_multiplier=1,
)

# Scheduled tasks
celery_app.conf.beat_schedule = {
    "sync-all-channels-daily": {
        "task": "backend.tasks.sync_all_channels",
        "schedule": crontab(hour=2, minute=0),  # Run at 2 AM UTC
    },
    "cleanup-old-data-weekly": {
        "task": "backend.tasks.cleanup_old_data",
        "schedule": crontab(hour=3, minute=0, day_of_week=0),  # Sunday 3 AM
    },
}
