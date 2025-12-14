"""SQLAlchemy implementation of VoiceRepository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from avatar_api.application.interfaces.repository import VoiceRepository
from avatar_api.domain.entities import Voice
from avatar_api.infrastructure.database.models import VoiceModel


class SQLAlchemyVoiceRepository(VoiceRepository):
    """SQLAlchemy implementation of the Voice repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def create(self, voice: Voice) -> Voice:
        """Create a new voice in the database."""
        model = VoiceModel(
            id=voice.id,
            name=voice.name,
            provider=voice.provider,
            provider_voice_id=voice.provider_voice_id,
            is_cloned=voice.is_cloned,
            clone_audio_url=voice.clone_audio_url,
            config=voice.config,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def get_by_id(self, voice_id: str) -> Voice | None:
        """Get voice by ID."""
        result = await self.session.execute(select(VoiceModel).where(VoiceModel.id == voice_id))
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Voice]:
        """Get all voices with pagination."""
        result = await self.session.execute(
            select(VoiceModel).offset(skip).limit(limit).order_by(VoiceModel.created_at.desc())
        )
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]

    async def delete(self, voice_id: str) -> bool:
        """Delete a voice by ID."""
        result = await self.session.execute(select(VoiceModel).where(VoiceModel.id == voice_id))
        model = result.scalar_one_or_none()
        if not model:
            return False

        await self.session.delete(model)
        await self.session.commit()
        return True

    @staticmethod
    def _to_entity(model: VoiceModel) -> Voice:
        """Convert ORM model to domain entity."""
        return Voice(
            id=model.id,
            name=model.name,
            provider=model.provider,
            provider_voice_id=model.provider_voice_id,
            is_cloned=model.is_cloned,
            clone_audio_url=model.clone_audio_url,
            config=model.config or {},
            created_at=model.created_at,
        )

