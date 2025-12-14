"""Application layer interfaces."""

from avatar_api.application.interfaces.provider import (
    ImageGenerationProvider,
    TTSProvider,
    VideoGenerationProvider,
)
from avatar_api.application.interfaces.repository import (
    AgentRepository,
    JobRepository,
)
from avatar_api.application.interfaces.storage import StorageProvider

__all__ = [
    "AgentRepository",
    "JobRepository",
    "ImageGenerationProvider",
    "VideoGenerationProvider",
    "TTSProvider",
    "StorageProvider",
]

