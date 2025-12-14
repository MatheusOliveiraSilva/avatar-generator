"""Cost estimation utilities."""

from dataclasses import dataclass

from avatar_api.application.interfaces.provider import (
    ImageGenerationProvider,
    VideoGenerationProvider,
)
from avatar_api.config import get_settings
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


@dataclass
class CostEstimate:
    """Cost estimate breakdown."""

    script_generation: float
    image_generation: float
    video_generation: float
    storage: float
    total: float

    def is_within_budget(self, max_cost: float) -> bool:
        """
        Check if estimate is within budget.

        Args:
            max_cost: Maximum allowed cost

        Returns:
            True if within budget
        """
        return self.total <= max_cost

    def to_dict(self) -> dict[str, float]:
        """Convert to dictionary."""
        return {
            "script_generation": self.script_generation,
            "image_generation": self.image_generation,
            "video_generation": self.video_generation,
            "storage": self.storage,
            "total": self.total,
        }


class CostEstimator:
    """Cost estimator for video generation jobs."""

    # Gemini Flash pricing (approximate)
    SCRIPT_COST_PER_1K_TOKENS = 0.00001

    def __init__(
        self,
        image_provider: ImageGenerationProvider,
        video_provider: VideoGenerationProvider,
        max_cost_per_job: float | None = None,
    ):
        """
        Initialize cost estimator.

        Args:
            image_provider: Image generation provider
            video_provider: Video generation provider
            max_cost_per_job: Maximum cost per job (defaults to settings)
        """
        self.image_provider = image_provider
        self.video_provider = video_provider
        self.max_cost = max_cost_per_job or settings.max_cost_per_job_usd

    def estimate(self, theme_prompt: str, image_count: int = 3, video_duration: int = 15) -> CostEstimate:
        """
        Estimate total cost for a video generation job.

        Args:
            theme_prompt: User's theme prompt
            image_count: Number of images to generate
            video_duration: Video duration in seconds

        Returns:
            Cost estimate breakdown
        """
        script_cost = self._estimate_script_cost(theme_prompt)
        image_cost = self.image_provider.estimate_cost(image_count)
        video_cost = self.video_provider.estimate_cost(video_duration)
        storage_cost = 0.01  # MinIO storage is negligible

        total = script_cost + image_cost + video_cost + storage_cost

        estimate = CostEstimate(
            script_generation=script_cost,
            image_generation=image_cost,
            video_generation=video_cost,
            storage=storage_cost,
            total=total,
        )

        logger.info(
            "cost_estimated",
            script=script_cost,
            images=image_cost,
            video=video_cost,
            total=total,
            within_budget=estimate.is_within_budget(self.max_cost),
        )

        return estimate

    def _estimate_script_cost(self, prompt: str) -> float:
        """
        Estimate script generation cost.

        Uses rough heuristic: input prompt + expected output.

        Args:
            prompt: User's theme prompt

        Returns:
            Estimated cost in USD
        """
        # Estimate tokens: ~4 chars per token
        input_tokens = len(prompt) / 4
        # Expect output to be ~10x longer
        output_tokens = input_tokens * 10
        total_tokens = input_tokens + output_tokens

        # Cost per 1K tokens
        cost = (total_tokens / 1000) * self.SCRIPT_COST_PER_1K_TOKENS

        return max(cost, 0.001)  # Minimum $0.001

