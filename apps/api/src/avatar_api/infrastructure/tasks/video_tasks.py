"""Video generation Celery tasks."""

import asyncio
from typing import Any

from avatar_api.domain.enums import JobStatus
from avatar_api.infrastructure.database.repositories import (
    SQLAlchemyAgentRepository,
    SQLAlchemyJobRepository,
)
from avatar_api.infrastructure.database.session import AsyncSessionLocal
from avatar_api.infrastructure.tasks.celery_app import celery_app
from avatar_api.orchestration import create_video_pipeline
from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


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
            await job_repo.update(job)
            await session.commit()

            logger.info("pipeline_starting", job_id=job_id, agent_id=agent.id)

            # Create pipeline
            pipeline = create_video_pipeline()

            # Build initial state
            initial_state: PipelineState = {
                "job_id": job_id,
                "agent_id": agent.id,
                "theme_prompt": job.theme_prompt,
                "background_prompt": job.background_prompt,
                "persona_prompt": agent.persona_prompt,
                "reference_images": [],  # TODO: Load from MinIO based on agent.reference_images_folder
                "estimated_cost": 0.0,
                "actual_cost": 0.0,
                "cost_approved": False,
                "max_cost": 5.0,
                "generated_image_urls": [],
                "script": None,
                "video_url": None,
                "error": None,
                "retry_count": 0,
                "current_step": "starting",
            }

            # Execute pipeline
            logger.info("pipeline_executing", job_id=job_id)
            final_state = await pipeline.ainvoke(initial_state)

            # Update job with results
            if final_state.get("error"):
                job.mark_as_failed(final_state["error"])
            else:
                job.script = final_state.get("script")
                job.generated_image_urls = final_state.get("generated_image_urls", [])
                job.video_url = final_state.get("video_url")
                job.estimated_cost_usd = final_state.get("estimated_cost")
                job.actual_cost_usd = final_state.get("actual_cost")
                job.mark_as_completed()

            await job_repo.update(job)
            await session.commit()

            logger.info(
                "pipeline_complete",
                job_id=job_id,
                success=not final_state.get("error"),
                actual_cost=final_state.get("actual_cost", 0.0),
            )

            return {
                "success": not final_state.get("error"),
                "job_id": job_id,
                "video_url": final_state.get("video_url"),
                "actual_cost": final_state.get("actual_cost", 0.0),
                "error": final_state.get("error"),
            }

        except Exception as e:
            logger.error("pipeline_execution_failed", job_id=job_id, error=str(e))
            raise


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

