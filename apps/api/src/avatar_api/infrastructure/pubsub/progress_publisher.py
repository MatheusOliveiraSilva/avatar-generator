"""Progress publisher for job updates."""

import json
from typing import Any

import structlog
from redis.asyncio import Redis

logger = structlog.get_logger(__name__)


class ProgressPublisher:
    """Publishes job progress updates to Redis pub/sub."""

    def __init__(self, redis_client: Redis):
        """
        Initialize progress publisher.

        Args:
            redis_client: Redis client for pub/sub
        """
        self.redis = redis_client

    async def publish_progress(
        self,
        job_id: str,
        step: str,
        progress: float,
        message: str,
        data: dict[str, Any] | None = None,
    ) -> None:
        """
        Publish progress update for a job.

        Args:
            job_id: ID of the job
            step: Current step (script_generation, image_generation, video_generation, completed, failed)
            progress: Progress value between 0.0 and 1.0
            message: Human-readable progress message
            data: Optional additional data to include in the update
        """
        channel = f"job_progress:{job_id}"

        payload = {
            "step": step,
            "progress": progress,
            "message": message,
        }

        if data:
            payload["data"] = data

        try:
            await self.redis.publish(channel, json.dumps(payload))

            logger.debug(
                "progress_published",
                job_id=job_id,
                step=step,
                progress=progress
            )

        except Exception as e:
            logger.error(
                "progress_publish_failed",
                job_id=job_id,
                step=step,
                error=str(e)
            )


async def create_progress_publisher(redis_url: str) -> ProgressPublisher:
    """
    Create a progress publisher instance.

    Args:
        redis_url: Redis connection URL

    Returns:
        ProgressPublisher instance
    """
    from redis.asyncio import from_url
    redis_client = await from_url(redis_url)
    return ProgressPublisher(redis_client)

