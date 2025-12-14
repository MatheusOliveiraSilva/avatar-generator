"""Repository interfaces."""

from abc import ABC, abstractmethod

from avatar_api.domain.entities import Agent, Job, Voice


class AgentRepository(ABC):
    """Abstract repository for Agent entities."""

    @abstractmethod
    async def create(self, agent: Agent) -> Agent:
        """Create a new agent."""
        pass

    @abstractmethod
    async def get_by_id(self, agent_id: str) -> Agent | None:
        """Get agent by ID."""
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Agent]:
        """Get all agents with pagination."""
        pass

    @abstractmethod
    async def update(self, agent: Agent) -> Agent:
        """Update an existing agent."""
        pass

    @abstractmethod
    async def delete(self, agent_id: str) -> bool:
        """Delete an agent by ID."""
        pass


class VoiceRepository(ABC):
    """Abstract repository for Voice entities."""

    @abstractmethod
    async def create(self, voice: Voice) -> Voice:
        """Create a new voice."""
        pass

    @abstractmethod
    async def get_by_id(self, voice_id: str) -> Voice | None:
        """Get voice by ID."""
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Voice]:
        """Get all voices with pagination."""
        pass

    @abstractmethod
    async def delete(self, voice_id: str) -> bool:
        """Delete a voice by ID."""
        pass


class JobRepository(ABC):
    """Abstract repository for Job entities."""

    @abstractmethod
    async def create(self, job: Job) -> Job:
        """Create a new job."""
        pass

    @abstractmethod
    async def get_by_id(self, job_id: str) -> Job | None:
        """Get job by ID."""
        pass

    @abstractmethod
    async def get_all(
        self, skip: int = 0, limit: int = 100, agent_id: str | None = None, status: str | None = None
    ) -> list[Job]:
        """Get all jobs with optional filters."""
        pass

    @abstractmethod
    async def update(self, job: Job) -> Job:
        """Update an existing job."""
        pass

