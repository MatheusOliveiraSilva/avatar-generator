"""Agent API schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentCreate(BaseModel):
    """Schema for creating an agent."""

    name: str = Field(..., min_length=1, max_length=255)
    persona_prompt: str = Field(..., min_length=1)
    catchphrases: list[str] = Field(default_factory=list)
    content_rules: dict[str, Any] = Field(default_factory=dict)
    default_background: str | None = None
    default_voice_id: str | None = None


class AgentUpdate(BaseModel):
    """Schema for updating an agent."""

    name: str | None = Field(None, min_length=1, max_length=255)
    persona_prompt: str | None = Field(None, min_length=1)
    catchphrases: list[str] | None = None
    content_rules: dict[str, Any] | None = None
    default_background: str | None = None
    default_voice_id: str | None = None


class AgentResponse(BaseModel):
    """Schema for agent response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    persona_prompt: str
    catchphrases: list[str]
    content_rules: dict[str, Any]
    default_background: str | None
    reference_images_folder: str | None
    default_voice_id: str | None
    created_at: datetime
    updated_at: datetime

