"""Dependency injection for FastAPI."""

from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from avatar_api.application.services import AgentService, JobService, VoiceService
from avatar_api.infrastructure.database.repositories import (
    SQLAlchemyAgentRepository,
    SQLAlchemyJobRepository,
    SQLAlchemyVoiceRepository,
)
from avatar_api.infrastructure.database.session import get_db
from avatar_api.infrastructure.storage import MinIOStorage


async def get_agent_service(
    db: AsyncSession = Depends(get_db),
) -> AsyncGenerator[AgentService, None]:
    """
    Get agent service instance.

    Args:
        db: Database session

    Yields:
        AgentService instance
    """
    repository = SQLAlchemyAgentRepository(db)
    storage = MinIOStorage()
    yield AgentService(repository, storage)


async def get_voice_service(
    db: AsyncSession = Depends(get_db),
) -> AsyncGenerator[VoiceService, None]:
    """
    Get voice service instance.

    Args:
        db: Database session

    Yields:
        VoiceService instance
    """
    repository = SQLAlchemyVoiceRepository(db)
    yield VoiceService(repository)


async def get_job_service(
    db: AsyncSession = Depends(get_db),
) -> AsyncGenerator[JobService, None]:
    """
    Get job service instance.

    Args:
        db: Database session

    Yields:
        JobService instance
    """
    repository = SQLAlchemyJobRepository(db)
    yield JobService(repository)


# Export for convenience
__all__ = [
    "get_db",
    "get_agent_service",
    "get_voice_service",
    "get_job_service",
]

