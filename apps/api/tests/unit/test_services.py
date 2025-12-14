"""Unit tests for services."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from avatar_api.application.services import AgentService, VoiceService, JobService
from avatar_api.domain.entities import Agent, Voice, Job
from avatar_api.domain.enums import JobStatus


@pytest.mark.asyncio
async def test_agent_service_create():
    """Test agent creation service."""
    # Arrange
    mock_repo = AsyncMock()
    mock_storage = MagicMock()
    
    expected_agent = Agent(
        id=str(uuid4()),
        name="Test Agent",
        persona_prompt="A test persona",
        catchphrases=["Hello", "World"],
    )
    mock_repo.create.return_value = expected_agent
    
    service = AgentService(mock_repo, mock_storage)
    
    # Act
    result = await service.create_agent(
        name="Test Agent",
        persona_prompt="A test persona",
        catchphrases=["Hello", "World"],
    )
    
    # Assert
    assert result.name == "Test Agent"
    assert result.persona_prompt == "A test persona"
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_voice_service_create():
    """Test voice creation service."""
    # Arrange
    mock_repo = AsyncMock()
    expected_voice = Voice(
        id=str(uuid4()),
        name="Test Voice",
        provider="elevenlabs",
    )
    mock_repo.create.return_value = expected_voice
    
    service = VoiceService(mock_repo)
    
    # Act
    result = await service.create_voice(
        name="Test Voice",
        provider="elevenlabs",
    )
    
    # Assert
    assert result.name == "Test Voice"
    assert result.provider == "elevenlabs"
    mock_repo.create.assert_called_once()


@pytest.mark.asyncio
async def test_job_service_create():
    """Test job creation service."""
    # Arrange
    mock_repo = AsyncMock()
    agent_id = str(uuid4())
    expected_job = Job(
        id=str(uuid4()),
        agent_id=agent_id,
        theme_prompt="Test video",
        status=JobStatus.PENDING,
    )
    mock_repo.create.return_value = expected_job
    
    service = JobService(mock_repo)
    
    # Act
    result = await service.create_job(
        agent_id=agent_id,
        theme_prompt="Test video",
    )
    
    # Assert
    assert result.agent_id == agent_id
    assert result.theme_prompt == "Test video"
    assert result.status == JobStatus.PENDING
    mock_repo.create.assert_called_once()

