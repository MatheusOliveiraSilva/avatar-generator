"""Voice domain entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Voice:
    """Voice domain entity representing a voice configuration."""

    id: str
    name: str
    provider: str
    provider_voice_id: str | None = None
    is_cloned: bool = False
    clone_audio_url: str | None = None
    config: dict[str, Any] = field(default_factory=dict)
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        """Validate voice data after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Voice name cannot be empty")
        if not self.provider or not self.provider.strip():
            raise ValueError("Voice provider cannot be empty")

