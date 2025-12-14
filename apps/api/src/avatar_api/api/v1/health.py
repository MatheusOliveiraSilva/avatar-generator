"""Health check endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def health_check() -> dict[str, str]:
    """
    Comprehensive health check.

    Returns:
        dict: Health status with service checks
    """
    return {
        "status": "healthy",
        "api": "operational",
        "database": "not_connected",  # Will be implemented in Phase 1
        "redis": "not_connected",  # Will be implemented in Phase 1
        "minio": "not_connected",  # Will be implemented in Phase 1
    }

