"""Integration tests for the video generation pipeline."""

import pytest

from avatar_api.orchestration import create_video_pipeline
from avatar_api.orchestration.state import PipelineState


@pytest.mark.asyncio
async def test_pipeline_cost_estimation():
    """Test pipeline cost estimation step."""
    # Arrange
    pipeline = create_video_pipeline()
    state: PipelineState = {
        "job_id": "test-job-1",
        "agent_id": "test-agent-1",
        "theme_prompt": "A video about farming",
        "background_prompt": None,
        "persona_prompt": "A friendly farmer",
        "reference_images": [],
        "estimated_cost": 0.0,
        "actual_cost": 0.0,
        "cost_approved": False,
        "max_cost": 5.0,
        "generated_image_urls": [],
        "script": None,
        "video_url": None,
        "error": None,
        "retry_count": 0,
        "current_step": "starting",
    }

    # Act
    # Note: Full pipeline execution requires API keys and takes time
    # For unit testing, we'd mock the providers
    # Here we just test the pipeline structure

    # Assert
    assert pipeline is not None
    # In a real test with mocked providers, you would:
    # result = await pipeline.ainvoke(state)
    # assert result["estimated_cost"] > 0
    # assert result["cost_approved"] in [True, False]


@pytest.mark.asyncio
async def test_pipeline_budget_rejection():
    """Test that pipeline rejects jobs over budget."""
    # This would require mocked providers to test properly
    # Placeholder for integration test
    pass


@pytest.mark.asyncio
async def test_pipeline_error_handling():
    """Test pipeline error handling."""
    # This would require mocked providers to test properly
    # Placeholder for integration test
    pass

