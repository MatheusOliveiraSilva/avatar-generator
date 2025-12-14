"""Dependency injection for FastAPI."""

from collections.abc import AsyncGenerator

from fastapi import Depends
from redis.asyncio import Redis, from_url
from sqlalchemy.ext.asyncio import AsyncSession

from avatar_api.application.interfaces.repository import AgentRepository, JobRepository
from avatar_api.application.interfaces.storage import StorageProvider
from avatar_api.application.services import AgentService, JobService
from avatar_api.config import get_settings
from avatar_api.infrastructure.database.repositories import (
    SQLAlchemyAgentRepository,
    SQLAlchemyJobRepository,
)
from avatar_api.infrastructure.database.session import get_db
from avatar_api.infrastructure.storage import MinIOStorageProvider

settings = get_settings()


async def get_redis_client() -> AsyncGenerator[Redis, None]:
    """
    Get Redis client instance.

    Yields:
        Redis client
    """
    redis = await from_url(settings.redis_url, encoding="utf-8", decode_responses=True)
    try:
        yield redis
    finally:
        await redis.close()


async def get_storage_provider() -> AsyncGenerator[StorageProvider, None]:
    """
    Get storage provider instance.

    Yields:
        StorageProvider instance
    """
    yield MinIOStorageProvider()


async def get_agent_repository(
    db: AsyncSession = Depends(get_db),
) -> AsyncGenerator[AgentRepository, None]:
    """
    Get agent repository instance.

    Args:
        db: Database session

    Yields:
        AgentRepository instance
    """
    yield SQLAlchemyAgentRepository(db)


async def get_job_repository(
    db: AsyncSession = Depends(get_db),
) -> AsyncGenerator[JobRepository, None]:
    """
    Get job repository instance.

    Args:
        db: Database session

    Yields:
        JobRepository instance
    """
    yield SQLAlchemyJobRepository(db)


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
    storage = MinIOStorageProvider()
    yield AgentService(repository, storage)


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
    "get_redis_client",
    "get_storage_provider",
    "get_agent_repository",
    "get_job_repository",
    "get_agent_service",
    "get_job_service",
]

