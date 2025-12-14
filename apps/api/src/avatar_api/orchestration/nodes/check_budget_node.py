"""Budget checking node."""

from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


async def check_budget_node(state: PipelineState) -> PipelineState:
    """
    Check if estimated cost is within budget.

    Args:
        state: Current pipeline state

    Returns:
        Updated state with budget approval status
    """
    logger.info("check_budget_started", job_id=state["job_id"])

    estimated = state.get("estimated_cost", 0.0)
    max_cost = state.get("max_cost", 5.0)

    # Check if within budget
    cost_approved = estimated <= max_cost

    state["cost_approved"] = cost_approved
    state["current_step"] = "check_budget"

    if not cost_approved:
        state["error"] = (
            f"Estimated cost ${estimated:.2f} exceeds maximum ${max_cost:.2f}"
        )
        logger.warning(
            "budget_exceeded",
            job_id=state["job_id"],
            estimated=estimated,
            max_cost=max_cost,
        )
    else:
        logger.info(
            "budget_approved",
            job_id=state["job_id"],
            estimated=estimated,
            max_cost=max_cost,
        )

    return state

