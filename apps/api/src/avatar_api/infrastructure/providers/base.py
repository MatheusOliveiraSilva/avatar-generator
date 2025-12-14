"""Base provider classes and utilities."""

from abc import ABC
from tenacity import retry, stop_after_attempt, wait_exponential

from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


class BaseProvider(ABC):
    """Base class for all providers with common retry logic."""

    @staticmethod
    def create_retry_decorator(max_attempts: int = 3):
        """
        Create a retry decorator with exponential backoff.

        Args:
            max_attempts: Maximum number of retry attempts

        Returns:
            Configured retry decorator
        """
        return retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(multiplier=1, min=2, max=10),
            reraise=True,
            before_sleep=lambda retry_state: logger.warning(
                "provider_retry_attempt",
                attempt=retry_state.attempt_number,
                wait=retry_state.next_action.sleep,
            ),
        )

