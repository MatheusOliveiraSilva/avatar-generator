"""Artifact storage node."""

from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


async def store_artifacts_node(state: PipelineState) -> PipelineState:
    """
    Store generated artifacts (placeholder for now).

    In production, this would:
    - Copy images to permanent storage
    - Process video (add watermark, optimize, etc.)
    - Generate thumbnails
    - Create metadata files

    Args:
        state: Current pipeline state

    Returns:
        Updated state
    """
    logger.info("store_artifacts_started", job_id=state["job_id"])

    try:
        # Placeholder: In production, move from temp to permanent storage
        logger.info(
            "artifacts_stored",
            job_id=state["job_id"],
            images=len(state.get("generated_image_urls", [])),
            has_video=bool(state.get("video_url")),
        )

        state["current_step"] = "store_artifacts"

        return state

    except Exception as e:
        logger.error("store_artifacts_failed", job_id=state["job_id"], error=str(e))
        state["error"] = f"Artifact storage failed: {str(e)}"
        return state

