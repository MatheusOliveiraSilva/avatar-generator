"""Image generation node."""

from avatar_api.infrastructure.providers import GeminiImageProvider
from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_images_node(state: PipelineState) -> PipelineState:
    """
    Generate images using Gemini with reference images.

    Args:
        state: Current pipeline state

    Returns:
        Updated state with generated image URLs
    """
    logger.info("generate_images_started", job_id=state["job_id"])

    try:
        # Initialize provider
        provider = GeminiImageProvider()

        # Get reference images
        reference_images = state.get("reference_images", [])

        # Generate images
        logger.info(
            "calling_gemini_for_images",
            job_id=state["job_id"],
            reference_count=len(reference_images),
        )

        image_urls = await provider.generate_images(
            reference_images=reference_images,
            prompt=state["theme_prompt"],
            count=3,
        )

        # Update state
        state["generated_image_urls"] = image_urls
        state["current_step"] = "generate_images"

        # Track cost
        cost = provider.estimate_cost(len(image_urls))
        state["actual_cost"] = state.get("actual_cost", 0.0) + cost

        logger.info(
            "generate_images_complete",
            job_id=state["job_id"],
            image_count=len(image_urls),
            cost=cost,
        )

        return state

    except Exception as e:
        logger.error("generate_images_failed", job_id=state["job_id"], error=str(e))
        state["error"] = f"Image generation failed: {str(e)}"
        return state

