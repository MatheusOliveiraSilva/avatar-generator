"""Gemini image generation provider."""

import io

import google.generativeai as genai
import structlog
from PIL import Image

from avatar_api.application.interfaces.image_provider import ImageGenerationProvider
from avatar_api.config import get_settings

logger = structlog.get_logger(__name__)

settings = get_settings()


class GeminiImageProvider(ImageGenerationProvider):
    """Gemini implementation for image generation."""

    def __init__(self, api_key: str | None = None):
        """
        Initialize Gemini image provider.

        Args:
            api_key: Gemini API key (defaults to settings)
        """
        self.api_key = api_key or settings.gemini_api_key
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

    async def generate_images(
        self,
        personality: str,
        count: int = 3,
    ) -> list[bytes]:
        """
        Generate reference images using Gemini.

        Note: As of Dec 2024, Gemini 2.0 Flash doesn't directly generate images.
        This implementation uses Imagen 3 through the Gemini API if available,
        or returns placeholder images for MVP.

        Args:
            personality: Description of the avatar's personality and appearance
            count: Number of images to generate

        Returns:
            List of image data as bytes
        """
        try:
            # For MVP: Generate descriptive prompts that can be used with image generation
            prompt = f"""Based on this personality description, create {count} detailed visual descriptions for reference images:

Personality: {personality}

For each image, describe:
- Physical appearance (face, hair, clothing)
- Expression and demeanor
- Setting and background
- Lighting and atmosphere

Format each description as a single paragraph, separated by "---"."""

            response = self.model.generate_content(prompt)
            descriptions = response.text.strip().split("---")

            logger.info(
                "image_descriptions_generated",
                count=len(descriptions),
                personality_length=len(personality)
            )

            # For MVP, create placeholder images with the descriptions
            # In production, these would be sent to Imagen 3 or similar
            images = []
            for idx, desc in enumerate(descriptions[:count]):
                # Create a simple colored placeholder image
                img = Image.new('RGB', (512, 512), color=(100 + idx * 30, 150, 200))
                
                # Convert to bytes
                img_byte_arr = io.BytesIO()
                img.save(img_byte_arr, format='PNG')
                images.append(img_byte_arr.getvalue())

            logger.warning(
                "using_placeholder_images",
                count=len(images),
                note="Replace with actual Imagen 3 integration in production"
            )

            return images

        except Exception as e:
            logger.error(
                "image_generation_failed",
                error=str(e),
                personality=personality[:50]
            )
            raise RuntimeError(f"Failed to generate images: {str(e)}") from e
