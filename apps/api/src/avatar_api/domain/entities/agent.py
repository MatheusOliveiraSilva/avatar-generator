"""Agent domain entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Agent:
    """Agent domain entity representing a fictional avatar."""

    id: str
    name: str
    personality_description: str
    reference_images_folder: str | None = None
    has_generated_images: bool = False
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        """Validate agent data after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Agent name cannot be empty")
        if not self.personality_description or not self.personality_description.strip():
            raise ValueError("Agent personality_description cannot be empty")

