"""Agent domain entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Agent:
    """Agent domain entity representing a fictional avatar."""

    id: str
    name: str
    persona_prompt: str
    catchphrases: list[str] = field(default_factory=list)
    content_rules: dict[str, Any] = field(default_factory=dict)
    default_background: str | None = None
    reference_images_folder: str | None = None
    default_voice_id: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        """Validate agent data after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Agent name cannot be empty")
        if not self.persona_prompt or not self.persona_prompt.strip():
            raise ValueError("Agent persona_prompt cannot be empty")

