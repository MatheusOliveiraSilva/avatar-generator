"""SQLAlchemy implementation of AgentRepository."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from avatar_api.application.interfaces.repository import AgentRepository
from avatar_api.domain.entities import Agent
from avatar_api.infrastructure.database.models import AgentModel


class SQLAlchemyAgentRepository(AgentRepository):
    """SQLAlchemy implementation of the Agent repository."""

    def __init__(self, session: AsyncSession):
        """Initialize repository with database session."""
        self.session = session

    async def create(self, agent: Agent) -> Agent:
        """Create a new agent in the database."""
        model = AgentModel(
            id=agent.id,
            name=agent.name,
            persona_prompt=agent.persona_prompt,
            catchphrases=agent.catchphrases,
            content_rules=agent.content_rules,
            default_background=agent.default_background,
            reference_images_folder=agent.reference_images_folder,
            default_voice_id=agent.default_voice_id,
        )
        self.session.add(model)
        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def get_by_id(self, agent_id: str) -> Agent | None:
        """Get agent by ID."""
        result = await self.session.execute(select(AgentModel).where(AgentModel.id == agent_id))
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Agent]:
        """Get all agents with pagination."""
        result = await self.session.execute(
            select(AgentModel).offset(skip).limit(limit).order_by(AgentModel.created_at.desc())
        )
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]

    async def update(self, agent: Agent) -> Agent:
        """Update an existing agent."""
        result = await self.session.execute(select(AgentModel).where(AgentModel.id == agent.id))
        model = result.scalar_one_or_none()
        if not model:
            raise ValueError(f"Agent with id {agent.id} not found")

        model.name = agent.name
        model.persona_prompt = agent.persona_prompt
        model.catchphrases = agent.catchphrases
        model.content_rules = agent.content_rules
        model.default_background = agent.default_background
        model.reference_images_folder = agent.reference_images_folder
        model.default_voice_id = agent.default_voice_id

        await self.session.commit()
        await self.session.refresh(model)
        return self._to_entity(model)

    async def delete(self, agent_id: str) -> bool:
        """Delete an agent by ID."""
        result = await self.session.execute(select(AgentModel).where(AgentModel.id == agent_id))
        model = result.scalar_one_or_none()
        if not model:
            return False

        await self.session.delete(model)
        await self.session.commit()
        return True

    @staticmethod
    def _to_entity(model: AgentModel) -> Agent:
        """Convert ORM model to domain entity."""
        return Agent(
            id=model.id,
            name=model.name,
            persona_prompt=model.persona_prompt,
            catchphrases=model.catchphrases or [],
            content_rules=model.content_rules or {},
            default_background=model.default_background,
            reference_images_folder=model.reference_images_folder,
            default_voice_id=model.default_voice_id,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

