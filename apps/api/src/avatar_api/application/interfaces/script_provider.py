"""Script generation provider interface."""

from abc import ABC, abstractmethod


class ScriptGenerationProvider(ABC):
    """Abstract interface for script generation providers."""

    @abstractmethod
    async def generate_script(
        self,
        personality: str,
        theme: str,
        background: str,
        duration_seconds: int = 30,
    ) -> str:
        """
        Generate a video script.

        Args:
            personality: Description of the avatar's personality, accent, and mannerisms
            theme: Theme/topic for the video
            background: Background/setting description
            duration_seconds: Target duration in seconds

        Returns:
            Generated script text
        """
        pass

