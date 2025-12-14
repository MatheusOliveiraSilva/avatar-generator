"""Video generation provider interface."""

from abc import ABC, abstractmethod


class VideoGenerationProvider(ABC):
    """Abstract interface for video generation providers."""

    @abstractmethod
    async def generate_video(
        self,
        script: str,
        background_prompt: str,
        reference_images: list[str] | None = None,
        duration_seconds: int = 30,
    ) -> str:
        """
        Generate a video with audio.

        Args:
            script: Text script for the video (will be used for narration/audio)
            background_prompt: Description of the background/setting
            reference_images: Optional list of reference image URLs
            duration_seconds: Target video duration in seconds

        Returns:
            URL of the generated video
        """
        pass

