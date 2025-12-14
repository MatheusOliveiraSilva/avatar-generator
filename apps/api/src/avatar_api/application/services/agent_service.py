"""Agent service - Business logic for agent management."""

from uuid import uuid4

from avatar_api.application.interfaces.repository import AgentRepository
from avatar_api.domain.entities import Agent
from avatar_api.infrastructure.storage import MinIOStorageProvider
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


class AgentService:
    """Service for managing agents."""

    def __init__(self, repository: AgentRepository, storage: MinIOStorageProvider):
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
        personality_description: str,
        reference_images_folder: str | None = None,
    ) -> Agent:
        """
        Create a new agent.

        Args:
            name: Agent name
            personality_description: Personality, accent, and mannerisms description
            reference_images_folder: Optional path to reference images folder

        Returns:
            Created agent
        """
        agent_id = str(uuid4())

        agent = Agent(
            id=agent_id,
            name=name,
            personality_description=personality_description,
            reference_images_folder=reference_images_folder,
            has_generated_images=False,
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
        personality_description: str | None = None,
        reference_images_folder: str | None = None,
    ) -> Agent | None:
        """
        Update an existing agent.

        Args:
            agent_id: Agent ID
            name: New name
            personality_description: New personality description
            reference_images_folder: New reference images folder path

        Returns:
            Updated agent or None if not found
        """
        agent = await self.repository.get_by_id(agent_id)
        if not agent:
            return None

        if name is not None:
            agent.name = name
        if personality_description is not None:
            agent.personality_description = personality_description
        if reference_images_folder is not None:
            agent.reference_images_folder = reference_images_folder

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

