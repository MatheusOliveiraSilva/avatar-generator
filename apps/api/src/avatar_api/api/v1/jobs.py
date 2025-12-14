"""Job management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from avatar_api.api.schemas import JobCreate, JobResponse
from avatar_api.application.services import JobService
from avatar_api.dependencies import get_job_service
from avatar_api.infrastructure.tasks import trigger_video_generation
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_data: JobCreate,
    service: JobService = Depends(get_job_service),
) -> JobResponse:
    """
    Create a new video generation job.

    This triggers the video generation pipeline asynchronously via Celery.
    """
    try:
        # Create job in database
        job = await service.create_job(
            agent_id=job_data.agent_id,
            theme_prompt=job_data.theme_prompt,
            background_prompt=job_data.background_prompt,
        )

        # Trigger Celery task
        logger.info("triggering_celery_task", job_id=job.id)
        task = trigger_video_generation.delay(job.id)

        logger.info(
            "celery_task_triggered",
            job_id=job.id,
            task_id=task.id,
        )

        return JobResponse.model_validate(job)

    except Exception as e:
        logger.error("job_creation_failed", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create job: {str(e)}",
        )


@router.get("", response_model=list[JobResponse])
async def list_jobs(
    skip: int = 0,
    limit: int = 100,
    agent_id: str | None = None,
    status_filter: str | None = None,
    service: JobService = Depends(get_job_service),
) -> list[JobResponse]:
    """List all jobs with optional filters."""
    jobs = await service.list_jobs(
        skip=skip,
        limit=limit,
        agent_id=agent_id,
        status=status_filter,
    )
    return [JobResponse.model_validate(job) for job in jobs]


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    service: JobService = Depends(get_job_service),
) -> JobResponse:
    """Get job details and status."""
    job = await service.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    return JobResponse.model_validate(job)
