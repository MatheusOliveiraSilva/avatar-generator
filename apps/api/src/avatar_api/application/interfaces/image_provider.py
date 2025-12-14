"""Image generation provider interface."""

from abc import ABC, abstractmethod


class ImageGenerationProvider(ABC):
    """Abstract interface for image generation providers."""

    @abstractmethod
    async def generate_images(
        self,
        personality: str,
        count: int = 3,
    ) -> list[bytes]:
        """
        Generate reference images for an avatar.

        Args:
            personality: Description of the avatar's personality and appearance
            count: Number of images to generate

        Returns:
            List of image data as bytes
        """
        pass

