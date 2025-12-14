"""Video generation Celery tasks."""

import asyncio
from typing import Any

import structlog
from redis.asyncio import from_url

from avatar_api.application.pipeline.video_generation_graph import VideoGenerationPipeline
from avatar_api.config import get_settings
from avatar_api.domain.enums import JobStatus
from avatar_api.infrastructure.database.repositories import (
    SQLAlchemyAgentRepository,
    SQLAlchemyJobRepository,
)
from avatar_api.infrastructure.database.session import AsyncSessionLocal
from avatar_api.infrastructure.pubsub.progress_publisher import ProgressPublisher
from avatar_api.infrastructure.tasks.celery_app import celery_app

logger = structlog.get_logger(__name__)
settings = get_settings()


@celery_app.task(bind=True, name="trigger_video_generation")
def trigger_video_generation(self, job_id: str) -> dict[str, Any]:
    """
    Trigger video generation pipeline for a job.

    This is a Celery task that runs asynchronously.

    Args:
        self: Celery task instance
        job_id: Job ID to process

    Returns:
        Result dictionary with job status
    """
    logger.info("video_generation_task_started", job_id=job_id, task_id=self.request.id)

    try:
        # Run async pipeline in event loop
        result = asyncio.run(_run_pipeline(job_id))

        logger.info(
            "video_generation_task_complete",
            job_id=job_id,
            task_id=self.request.id,
            success=result.get("success", False),
        )

        return result

    except Exception as e:
        logger.error(
            "video_generation_task_failed",
            job_id=job_id,
            task_id=self.request.id,
            error=str(e),
            exc_info=True,
        )

        # Update job as failed
        asyncio.run(_mark_job_failed(job_id, str(e)))

        return {
            "success": False,
            "job_id": job_id,
            "error": str(e),
        }


async def _run_pipeline(job_id: str) -> dict[str, Any]:
    """
    Run the video generation pipeline.

    Args:
        job_id: Job ID

    Returns:
        Result dictionary
    """
    redis_client = None
    
    async with AsyncSessionLocal() as session:
        try:
            # Get job and agent from database
            job_repo = SQLAlchemyJobRepository(session)
            agent_repo = SQLAlchemyAgentRepository(session)

            job = await job_repo.get_by_id(job_id)
            if not job:
                raise ValueError(f"Job {job_id} not found")

            agent = await agent_repo.get_by_id(job.agent_id)
            if not agent:
                raise ValueError(f"Agent {job.agent_id} not found")

            # Mark job as processing
            job.status = JobStatus.PROCESSING
            job.current_step = "starting"
            await job_repo.update(job)
            await session.commit()

            logger.info("pipeline_starting", job_id=job_id, agent_id=agent.id)

            # Create Redis client for progress publishing
            redis_client = await from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True
            )
            progress_publisher = ProgressPublisher(redis_client)

            # Publish initial progress
            await progress_publisher.publish_progress(
                job_id=job_id,
                step="started",
                progress=0.0,
                message="Iniciando geração do vídeo..."
            )

            # Create and execute pipeline
            pipeline = VideoGenerationPipeline()
            
            logger.info("pipeline_executing", job_id=job_id)
            
            final_state = await pipeline.execute(
                job_id=job_id,
                agent=agent,
                theme=job.theme_prompt,
                background=job.background_prompt or "Ambiente neutro e profissional",
                progress_publisher=progress_publisher
            )

            # Update job with results
            if final_state.get("error"):
                job.status = JobStatus.FAILED
                job.error_message = final_state["error"]
                job.current_step = "failed"
            else:
                job.status = JobStatus.COMPLETED
                job.script = final_state.get("script")
                job.generated_image_urls = final_state.get("reference_images", [])
                job.video_url = final_state.get("video_url")
                job.current_step = "completed"

            await job_repo.update(job)
            await session.commit()

            logger.info(
                "pipeline_complete",
                job_id=job_id,
                success=not final_state.get("error"),
                video_url=final_state.get("video_url")
            )

            return {
                "success": not final_state.get("error"),
                "job_id": job_id,
                "video_url": final_state.get("video_url"),
                "error": final_state.get("error"),
            }

        except Exception as e:
            logger.error("pipeline_execution_failed", job_id=job_id, error=str(e), exc_info=True)
            raise
        
        finally:
            if redis_client:
                await redis_client.close()


async def _mark_job_failed(job_id: str, error: str) -> None:
    """
    Mark job as failed.

    Args:
        job_id: Job ID
        error: Error message
    """
    async with AsyncSessionLocal() as session:
        try:
            job_repo = SQLAlchemyJobRepository(session)
            job = await job_repo.get_by_id(job_id)
            if job:
                job.mark_as_failed(error)
                await job_repo.update(job)
                await session.commit()
        except Exception as e:
            logger.error("failed_to_mark_job_failed", job_id=job_id, error=str(e))

