"""Voice API schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class VoiceCreate(BaseModel):
    """Schema for creating a voice."""

    name: str = Field(..., min_length=1, max_length=255)
    provider: str = Field(..., min_length=1, max_length=50)
    provider_voice_id: str | None = None
    is_cloned: bool = False
    clone_audio_url: str | None = None
    config: dict[str, Any] = Field(default_factory=dict)


class VoiceResponse(BaseModel):
    """Schema for voice response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    provider: str
    provider_voice_id: str | None
    is_cloned: bool
    clone_audio_url: str | None
    config: dict[str, Any]
    created_at: datetime

