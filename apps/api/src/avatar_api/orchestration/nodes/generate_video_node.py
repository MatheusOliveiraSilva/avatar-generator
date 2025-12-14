"""Video generation node."""

from avatar_api.infrastructure.providers import VeoVideoProvider
from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


async def generate_video_node(state: PipelineState) -> PipelineState:
    """
    Generate video using Veo 3.1 with generated images.

    Args:
        state: Current pipeline state

    Returns:
        Updated state with video URL
    """
    logger.info("generate_video_started", job_id=state["job_id"])

    try:
        # Initialize provider
        provider = VeoVideoProvider()

        # Get generated images
        reference_images = state.get("generated_image_urls", [])

        if not reference_images:
            raise ValueError("No images generated for video creation")

        # Build video prompt from script
        video_prompt = _build_video_prompt(
            script=state.get("script", ""),
            theme=state["theme_prompt"],
        )

        # Generate video
        logger.info(
            "calling_veo_for_video",
            job_id=state["job_id"],
            image_count=len(reference_images),
        )

        video_url = await provider.generate_video(
            reference_images=reference_images,
            prompt=video_prompt,
            duration_seconds=15,
        )

        # Update state
        state["video_url"] = video_url
        state["current_step"] = "generate_video"

        # Track cost
        cost = provider.estimate_cost(15)
        state["actual_cost"] = state.get("actual_cost", 0.0) + cost

        logger.info(
            "generate_video_complete",
            job_id=state["job_id"],
            video_url=video_url,
            cost=cost,
        )

        return state

    except Exception as e:
        logger.error("generate_video_failed", job_id=state["job_id"], error=str(e))
        state["error"] = f"Video generation failed: {str(e)}"
        return state


def _build_video_prompt(script: str, theme: str) -> str:
    """
    Build video generation prompt from script.

    Args:
        script: Generated script
        theme: Original theme

    Returns:
        Video generation prompt
    """
    return f"""Create a 15-second video based on this content:

Script Content: {script}

Theme: {theme}

The video should:
- Visually represent the script narrative
- Be dynamic and engaging
- Match the tone and energy of the script
- Flow smoothly from start to finish
- Be optimized for vertical (9:16) mobile viewing
"""

