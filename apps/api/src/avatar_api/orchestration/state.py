"""Pipeline state definition."""

from typing import TypedDict


class PipelineState(TypedDict, total=False):
    """State passed through the video generation pipeline."""

    # Job identification
    job_id: str
    agent_id: str

    # Input prompts
    theme_prompt: str
    background_prompt: str | None
    persona_prompt: str
    reference_images: list[str]

    # Cost tracking
    estimated_cost: float
    actual_cost: float
    cost_approved: bool
    max_cost: float

    # Artifacts
    script: str | None
    generated_image_urls: list[str]
    video_url: str | None

    # Error handling
    error: str | None
    retry_count: int

    # Step tracking
    current_step: str

