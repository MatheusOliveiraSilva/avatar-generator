"""SQLAlchemy implementation of JobRepository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from avatar_api.application.interfaces.repository import JobRepository
from avatar_api.domain.entities import Job
from avatar_api.domain.enums import JobStatus
from avatar_api.infrastructure.database.models import JobModel


class SQLAlchemyJobRepository(JobRepository):
    """SQLAlchemy implementation of the Job repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def create(self, job: Job) -> Job:
        """Create a new job in the database."""
        model = JobModel(
            id=job.id,
            agent_id=job.agent_id,
            theme_prompt=job.theme_prompt,
            background_prompt=job.background_prompt,
            status=job.status.value,
            current_step=job.current_step,
            error_message=job.error_message,
            script=job.script,
            generated_image_urls=job.generated_image_urls,
            video_url=job.video_url,
            estimated_cost_usd=job.estimated_cost_usd,
            actual_cost_usd=job.actual_cost_usd,
            job_metadata=job.metadata,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def get_by_id(self, job_id: str) -> Job | None:
        """Get job by ID."""
        result = await self.session.execute(select(JobModel).where(JobModel.id == job_id))
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_all(
        self, skip: int = 0, limit: int = 100, agent_id: str | None = None, status: str | None = None
    ) -> list[Job]:
        """Get all jobs with optional filters."""
        query = select(JobModel)

        if agent_id:
            query = query.where(JobModel.agent_id == agent_id)
        if status:
            query = query.where(JobModel.status == status)

        query = query.offset(skip).limit(limit).order_by(JobModel.created_at.desc())

        result = await self.session.execute(query)
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]

    async def update(self, job: Job) -> Job:
        """Update an existing job."""
        result = await self.session.execute(select(JobModel).where(JobModel.id == job.id))
        model = result.scalar_one_or_none()
        if not model:
            raise ValueError(f"Job with id {job.id} not found")

        model.status = job.status.value
        model.current_step = job.current_step
        model.error_message = job.error_message
        model.script = job.script
        model.generated_image_urls = job.generated_image_urls
        model.video_url = job.video_url
        model.estimated_cost_usd = job.estimated_cost_usd
        model.actual_cost_usd = job.actual_cost_usd
        model.job_metadata = job.metadata
        model.started_at = job.started_at
        model.completed_at = job.completed_at

        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    @staticmethod
    def _to_entity(model: JobModel) -> Job:
        """Convert ORM model to domain entity."""
        return Job(
            id=model.id,
            agent_id=model.agent_id,
            theme_prompt=model.theme_prompt,
            background_prompt=model.background_prompt,
            status=JobStatus(model.status),
            current_step=model.current_step,
            error_message=model.error_message,
            script=model.script,
            generated_image_urls=model.generated_image_urls or [],
            video_url=model.video_url,
            estimated_cost_usd=float(model.estimated_cost_usd) if model.estimated_cost_usd else None,
            actual_cost_usd=float(model.actual_cost_usd) if model.actual_cost_usd else None,
            metadata=model.job_metadata or {},
            created_at=model.created_at,
            started_at=model.started_at,
            completed_at=model.completed_at,
            updated_at=model.updated_at,
        )

