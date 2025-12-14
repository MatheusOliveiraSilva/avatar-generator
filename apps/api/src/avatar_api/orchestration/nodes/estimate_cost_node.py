"""Cost estimation node."""

from avatar_api.infrastructure.providers import GeminiImageProvider, VeoVideoProvider
from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.cost_estimator import CostEstimator
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


async def estimate_cost_node(state: PipelineState) -> PipelineState:
    """
    Estimate the cost of video generation.

    Args:
        state: Current pipeline state

    Returns:
        Updated state with cost estimate
    """
    logger.info("estimate_cost_started", job_id=state["job_id"])

    try:
        # Initialize providers
        image_provider = GeminiImageProvider()
        video_provider = VeoVideoProvider()

        # Create cost estimator
        estimator = CostEstimator(
            image_provider=image_provider,
            video_provider=video_provider,
        )

        # Estimate cost
        estimate = estimator.estimate(
            theme_prompt=state["theme_prompt"],
            image_count=3,
            video_duration=15,
        )

        # Update state
        state["estimated_cost"] = estimate.total
        state["max_cost"] = estimator.max_cost
        state["actual_cost"] = 0.0
        state["current_step"] = "estimate_cost"

        logger.info(
            "estimate_cost_complete",
            job_id=state["job_id"],
            estimated=estimate.total,
            max_cost=estimator.max_cost,
        )

        return state

    except Exception as e:
        logger.error("estimate_cost_failed", job_id=state["job_id"], error=str(e))
        state["error"] = f"Cost estimation failed: {str(e)}"
        return state

