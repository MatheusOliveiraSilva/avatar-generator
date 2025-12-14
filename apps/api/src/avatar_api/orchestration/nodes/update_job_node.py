"""Job update node."""

from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


async def update_job_node(state: PipelineState) -> PipelineState:
    """
    Update job status in database (final node).

    This will be connected to the repository in the Celery task.

    Args:
        state: Current pipeline state

    Returns:
        Updated state
    """
    logger.info("update_job_started", job_id=state["job_id"])

    try:
        # This will be handled by the Celery task
        # which has access to the database session
        logger.info(
            "job_update_ready",
            job_id=state["job_id"],
            has_error=bool(state.get("error")),
            actual_cost=state.get("actual_cost", 0.0),
        )

        state["current_step"] = "update_job"

        return state

    except Exception as e:
        logger.error("update_job_failed", job_id=state["job_id"], error=str(e))
        state["error"] = f"Job update failed: {str(e)}"
        return state

