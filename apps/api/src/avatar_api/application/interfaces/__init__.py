"""Application layer interfaces."""

from avatar_api.application.interfaces.provider import (
    ImageGenerationProvider,
    TTSProvider,
    VideoGenerationProvider,
)
from avatar_api.application.interfaces.repository import (
    AgentRepository,
    JobRepository,
    VoiceRepository,
)

__all__ = [
    "AgentRepository",
    "VoiceRepository",
    "JobRepository",
    "ImageGenerationProvider",
    "VideoGenerationProvider",
    "TTSProvider",
]

