"""Voice service - Business logic for voice management."""

from uuid import uuid4

from avatar_api.application.interfaces.repository import VoiceRepository
from avatar_api.domain.entities import Voice
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


class VoiceService:
    """Service for managing voices."""

    def __init__(self, repository: VoiceRepository):
        """
        Initialize voice service.

        Args:
            repository: Voice repository
        """
        self.repository = repository

    async def create_voice(
        self,
        name: str,
        provider: str,
        provider_voice_id: str | None = None,
        is_cloned: bool = False,
        clone_audio_url: str | None = None,
        config: dict | None = None,
    ) -> Voice:
        """
        Create a new voice.

        Args:
            name: Voice name
            provider: Provider name (e.g., 'elevenlabs', 'openai')
            provider_voice_id: Provider's voice ID
            is_cloned: Whether this is a cloned voice
            clone_audio_url: URL to cloning audio
            config: Additional configuration

        Returns:
            Created voice
        """
        voice = Voice(
            id=str(uuid4()),
            name=name,
            provider=provider,
            provider_voice_id=provider_voice_id,
            is_cloned=is_cloned,
            clone_audio_url=clone_audio_url,
            config=config or {},
        )

        created_voice = await self.repository.create(voice)
        logger.info("voice_created", voice_id=created_voice.id, name=created_voice.name)
        return created_voice

    async def get_voice(self, voice_id: str) -> Voice | None:
        """Get voice by ID."""
        return await self.repository.get_by_id(voice_id)

    async def list_voices(self, skip: int = 0, limit: int = 100) -> list[Voice]:
        """List all voices with pagination."""
        return await self.repository.get_all(skip=skip, limit=limit)

    async def delete_voice(self, voice_id: str) -> bool:
        """
        Delete a voice.

        Args:
            voice_id: Voice ID

        Returns:
            True if deleted, False if not found
        """
        deleted = await self.repository.delete(voice_id)
        if deleted:
            logger.info("voice_deleted", voice_id=voice_id)
        return deleted

