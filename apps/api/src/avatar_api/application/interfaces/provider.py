"""Provider interfaces (Strategy Pattern)."""

from abc import ABC, abstractmethod


class ImageGenerationProvider(ABC):
    """Abstract interface for image generation providers."""

    @abstractmethod
    async def generate_images(
        self, reference_images: list[str], prompt: str, count: int = 3
    ) -> list[str]:
        """
        Generate images based on reference images and prompt.

        Args:
            reference_images: List of URLs or paths to reference images
            prompt: Generation prompt
            count: Number of images to generate

        Returns:
            List of generated image URLs
        """
        pass

    @abstractmethod
    def estimate_cost(self, count: int) -> float:
        """
        Estimate cost for generating images.

        Args:
            count: Number of images

        Returns:
            Estimated cost in USD
        """
        pass


class VideoGenerationProvider(ABC):
    """Abstract interface for video generation providers."""

    @abstractmethod
    async def generate_video(
        self, reference_images: list[str], prompt: str, duration_seconds: int = 15
    ) -> str:
        """
        Generate video based on reference images and prompt.

        Args:
            reference_images: List of URLs or paths to reference images
            prompt: Generation prompt
            duration_seconds: Video duration

        Returns:
            Generated video URL
        """
        pass

    @abstractmethod
    def estimate_cost(self, duration: int) -> float:
        """
        Estimate cost for generating video.

        Args:
            duration: Video duration in seconds

        Returns:
            Estimated cost in USD
        """
        pass


class TTSProvider(ABC):
    """Abstract interface for Text-to-Speech providers."""

    @abstractmethod
    async def synthesize(self, text: str, voice_id: str, **kwargs) -> str:
        """
        Synthesize speech from text.

        Args:
            text: Text to synthesize
            voice_id: Voice identifier
            **kwargs: Additional provider-specific parameters

        Returns:
            Audio file URL
        """
        pass

    @abstractmethod
    def estimate_cost(self, text: str) -> float:
        """
        Estimate cost for text synthesis.

        Args:
            text: Text to synthesize

        Returns:
            Estimated cost in USD
        """
        pass

