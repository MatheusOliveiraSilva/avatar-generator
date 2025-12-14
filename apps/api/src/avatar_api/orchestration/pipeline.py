"""LangGraph pipeline definition."""

from langgraph.graph import END, StateGraph

from avatar_api.orchestration.nodes import (
    check_budget_node,
    estimate_cost_node,
    generate_images_node,
    generate_script_node,
    generate_video_node,
    store_artifacts_node,
    update_job_node,
)
from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


def create_video_pipeline() -> StateGraph:
    """
    Create the video generation pipeline using LangGraph.

    Returns:
        Compiled StateGraph
    """
    logger.info("creating_pipeline")

    # Create graph
    graph = StateGraph(PipelineState)

    # Add nodes
    graph.add_node("estimate_cost", estimate_cost_node)
    graph.add_node("check_budget", check_budget_node)
    graph.add_node("generate_script", generate_script_node)
    graph.add_node("generate_images", generate_images_node)
    graph.add_node("generate_video", generate_video_node)
    graph.add_node("store_artifacts", store_artifacts_node)
    graph.add_node("update_job", update_job_node)

    # Set entry point
    graph.set_entry_point("estimate_cost")

    # Define edges
    graph.add_edge("estimate_cost", "check_budget")

    # Conditional: proceed only if budget approved
    graph.add_conditional_edges(
        "check_budget",
        _should_continue_after_budget,
        {
            "continue": "generate_script",
            "cancel": "update_job",  # Update job with error
        },
    )

    # Linear flow after budget check
    graph.add_edge("generate_script", "generate_images")
    graph.add_edge("generate_images", "generate_video")
    graph.add_edge("generate_video", "store_artifacts")
    graph.add_edge("store_artifacts", "update_job")
    graph.add_edge("update_job", END)

    logger.info("pipeline_created")

    return graph.compile()


def _should_continue_after_budget(state: PipelineState) -> str:
    """
    Determine if pipeline should continue after budget check.

    Args:
        state: Current state

    Returns:
        Next action: "continue" or "cancel"
    """
    if state.get("cost_approved", False) and not state.get("error"):
        return "continue"
    return "cancel"

