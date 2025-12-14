"""Job API schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from avatar_api.domain.enums import JobStatus


class JobCreate(BaseModel):
    """Schema for creating a job."""

    agent_id: str = Field(..., min_length=1)
    theme_prompt: str = Field(..., min_length=1)
    background_prompt: str | None = None


class JobResponse(BaseModel):
    """Schema for job response."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    agent_id: str
    theme_prompt: str
    background_prompt: str | None
    status: JobStatus
    current_step: str | None
    error_message: str | None
    script: str | None
    generated_image_urls: list[str]
    video_url: str | None
    estimated_cost_usd: float | None
    actual_cost_usd: float | None
    metadata: dict[str, Any]
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    updated_at: datetime

