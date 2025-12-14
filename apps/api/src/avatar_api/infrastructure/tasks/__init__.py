"""Celery tasks."""

from avatar_api.infrastructure.tasks.celery_app import celery_app
from avatar_api.infrastructure.tasks.video_tasks import trigger_video_generation

__all__ = ["celery_app", "trigger_video_generation"]

