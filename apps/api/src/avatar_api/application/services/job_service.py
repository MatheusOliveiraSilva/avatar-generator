"""Job service - Business logic for job management."""

from uuid import uuid4

from avatar_api.application.interfaces.repository import JobRepository
from avatar_api.domain.entities import Job
from avatar_api.domain.enums import JobStatus
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


class JobService:
    """Service for managing video generation jobs."""

    def __init__(self, repository: JobRepository):
        """
        Initialize job service.

        Args:
            repository: Job repository
        """
        self.repository = repository

    async def create_job(
        self,
        agent_id: str,
        theme_prompt: str,
        background_prompt: str | None = None,
    ) -> Job:
        """
        Create a new video generation job.

        Args:
            agent_id: Agent ID
            theme_prompt: Theme/topic for the video
            background_prompt: Optional background override

        Returns:
            Created job
        """
        job = Job(
            id=str(uuid4()),
            agent_id=agent_id,
            theme_prompt=theme_prompt,
            background_prompt=background_prompt,
            status=JobStatus.PENDING,
        )

        created_job = await self.repository.create(job)
        logger.info(
            "job_created",
            job_id=created_job.id,
            agent_id=agent_id,
            status=created_job.status.value,
        )
        return created_job

    async def get_job(self, job_id: str) -> Job | None:
        """Get job by ID."""
        return await self.repository.get_by_id(job_id)

    async def list_jobs(
        self,
        skip: int = 0,
        limit: int = 100,
        agent_id: str | None = None,
        status: str | None = None,
    ) -> list[Job]:
        """
        List jobs with optional filters.

        Args:
            skip: Number of records to skip
            limit: Maximum records to return
            agent_id: Filter by agent ID
            status: Filter by status

        Returns:
            List of jobs
        """
        return await self.repository.get_all(
            skip=skip,
            limit=limit,
            agent_id=agent_id,
            status=status,
        )

    async def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        current_step: str | None = None,
        error_message: str | None = None,
    ) -> Job | None:
        """
        Update job status.

        Args:
            job_id: Job ID
            status: New status
            current_step: Current processing step
            error_message: Error message if failed

        Returns:
            Updated job or None if not found
        """
        job = await self.repository.get_by_id(job_id)
        if not job:
            return None

        job.status = status
        job.current_step = current_step
        job.error_message = error_message

        if status == JobStatus.PROCESSING and not job.started_at:
            from datetime import datetime
            job.started_at = datetime.now()
        elif status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
            from datetime import datetime
            job.completed_at = datetime.now()

        updated_job = await self.repository.update(job)
        logger.info("job_status_updated", job_id=job_id, status=status.value)
        return updated_job

    async def update_job_artifacts(
        self,
        job_id: str,
        script: str | None = None,
        generated_image_urls: list[str] | None = None,
        video_url: str | None = None,
        estimated_cost_usd: float | None = None,
        actual_cost_usd: float | None = None,
    ) -> Job | None:
        """
        Update job artifacts.

        Args:
            job_id: Job ID
            script: Generated script
            generated_image_urls: Generated image URLs
            video_url: Generated video URL
            estimated_cost_usd: Estimated cost
            actual_cost_usd: Actual cost

        Returns:
            Updated job or None if not found
        """
        job = await self.repository.get_by_id(job_id)
        if not job:
            return None

        if script is not None:
            job.script = script
        if generated_image_urls is not None:
            job.generated_image_urls = generated_image_urls
        if video_url is not None:
            job.video_url = video_url
        if estimated_cost_usd is not None:
            job.estimated_cost_usd = estimated_cost_usd
        if actual_cost_usd is not None:
            job.actual_cost_usd = actual_cost_usd

        updated_job = await self.repository.update(job)
        logger.info("job_artifacts_updated", job_id=job_id)
        return updated_job

