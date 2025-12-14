"""Celery application configuration."""

from celery import Celery

from avatar_api.config import get_settings
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()

# Create Celery app
celery_app = Celery(
    "avatar_api",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["avatar_api.infrastructure.tasks.video_tasks"],
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour max per task
    task_soft_time_limit=3300,  # 55 minutes soft limit
    worker_prefetch_multiplier=1,  # Process one task at a time
    worker_max_tasks_per_child=10,  # Restart worker after 10 tasks
)

logger.info("celery_app_configured", broker=settings.celery_broker_url)

