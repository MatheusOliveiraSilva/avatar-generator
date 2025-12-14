"""Job domain entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from avatar_api.domain.enums import JobStatus


@dataclass
class Job:
    """Job domain entity representing a video generation job."""

    id: str
    agent_id: str
    theme_prompt: str
    status: JobStatus
    background_prompt: str | None = None
    current_step: str | None = None
    error_message: str | None = None
    script: str | None = None
    generated_image_urls: list[str] = field(default_factory=list)
    video_url: str | None = None
    estimated_cost_usd: float | None = None
    actual_cost_usd: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        """Validate job data after initialization."""
        if not self.agent_id or not self.agent_id.strip():
            raise ValueError("Job agent_id cannot be empty")
        if not self.theme_prompt or not self.theme_prompt.strip():
            raise ValueError("Job theme_prompt cannot be empty")

    def mark_as_processing(self, step: str) -> None:
        """Mark job as processing with current step."""
        self.status = JobStatus.PROCESSING
        self.current_step = step
        if not self.started_at:
            self.started_at = datetime.now()

    def mark_as_completed(self) -> None:
        """Mark job as completed."""
        self.status = JobStatus.COMPLETED
        self.completed_at = datetime.now()
        self.current_step = None

    def mark_as_failed(self, error: str) -> None:
        """Mark job as failed with error message."""
        self.status = JobStatus.FAILED
        self.error_message = error
        self.completed_at = datetime.now()

