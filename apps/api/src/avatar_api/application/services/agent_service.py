"""Agent service - Business logic for agent management."""

from uuid import uuid4

from avatar_api.application.interfaces.repository import AgentRepository
from avatar_api.domain.entities import Agent
from avatar_api.infrastructure.storage import MinIOStorage
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


class AgentService:
    """Service for managing agents."""

    def __init__(self, repository: AgentRepository, storage: MinIOStorage):
        """
        Initialize agent service.

        Args:
            repository: Agent repository
            storage: MinIO storage client
        """
        self.repository = repository
        self.storage = storage

    async def create_agent(
        self,
        name: str,
        persona_prompt: str,
        catchphrases: list[str] | None = None,
        content_rules: dict | None = None,
        default_background: str | None = None,
        default_voice_id: str | None = None,
        reference_images: list[tuple[bytes, str]] | None = None,
    ) -> Agent:
        """
        Create a new agent.

        Args:
            name: Agent name
            persona_prompt: Agent persona description
            catchphrases: List of agent catchphrases
            content_rules: Content generation rules
            default_background: Default background description
            default_voice_id: Default voice ID
            reference_images: List of (file_data, filename) tuples

        Returns:
            Created agent
        """
        agent_id = str(uuid4())
        folder_path = None

        # Upload reference images if provided
        if reference_images:
            folder_path = f"agents/{agent_id}/references"
            for file_data, filename in reference_images:
                await self.storage.upload_file(
                    file_data=file_data,
                    filename=f"{folder_path}/{filename}",
                    content_type="image/png",
                )
            logger.info("agent_images_uploaded", agent_id=agent_id, count=len(reference_images))

        agent = Agent(
            id=agent_id,
            name=name,
            persona_prompt=persona_prompt,
            catchphrases=catchphrases or [],
            content_rules=content_rules or {},
            default_background=default_background,
            reference_images_folder=folder_path,
            default_voice_id=default_voice_id,
        )

        created_agent = await self.repository.create(agent)
        logger.info("agent_created", agent_id=created_agent.id, name=created_agent.name)
        return created_agent

    async def get_agent(self, agent_id: str) -> Agent | None:
        """Get agent by ID."""
        return await self.repository.get_by_id(agent_id)

    async def list_agents(self, skip: int = 0, limit: int = 100) -> list[Agent]:
        """List all agents with pagination."""
        return await self.repository.get_all(skip=skip, limit=limit)

    async def update_agent(
        self,
        agent_id: str,
        name: str | None = None,
        persona_prompt: str | None = None,
        catchphrases: list[str] | None = None,
        content_rules: dict | None = None,
        default_background: str | None = None,
        default_voice_id: str | None = None,
    ) -> Agent | None:
        """
        Update an existing agent.

        Args:
            agent_id: Agent ID
            name: New name
            persona_prompt: New persona prompt
            catchphrases: New catchphrases
            content_rules: New content rules
            default_background: New default background
            default_voice_id: New default voice ID

        Returns:
            Updated agent or None if not found
        """
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            return None

        if name is not None:
            agent.name = name
        if persona_prompt is not None:
            agent.persona_prompt = persona_prompt
        if catchphrases is not None:
            agent.catchphrases = catchphrases
        if content_rules is not None:
            agent.content_rules = content_rules
        if default_background is not None:
            agent.default_background = default_background
        if default_voice_id is not None:
            agent.default_voice_id = default_voice_id

        updated_agent = await self.repository.update(agent)
        logger.info("agent_updated", agent_id=updated_agent.id)
        return updated_agent

    async def delete_agent(self, agent_id: str) -> bool:
        """
        Delete an agent.

        Args:
            agent_id: Agent ID

        Returns:
            True if deleted, False if not found
        """
        deleted = await self.repository.delete(agent_id)
        if deleted:
            logger.info("agent_deleted", agent_id=agent_id)
        return deleted

