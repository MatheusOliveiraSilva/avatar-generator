"""Agent API schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentCreate(BaseModel):
    """Schema for creating an agent."""

    name: str = Field(..., min_length=1, max_length=255)
    personality_description: str = Field(..., min_length=1, description="Personality, accent, and mannerisms")
    reference_images_folder: str | None = Field(None, description="Path to reference images folder")


class AgentUpdate(BaseModel):
    """Schema for updating an agent."""

    name: str | None = Field(None, min_length=1, max_length=255)
    personality_description: str | None = Field(None, min_length=1)
    reference_images_folder: str | None = None


class AgentResponse(BaseModel):
    """Schema for agent response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    personality_description: str
    reference_images_folder: str | None
    has_generated_images: bool
    created_at: datetime
    updated_at: datetime

