"""TTS provider implementations (stub for MVP)."""

from avatar_api.application.interfaces.provider import TTSProvider
from avatar_api.infrastructure.providers.base import BaseProvider
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)


class ElevenLabsTTSProvider(BaseProvider, TTSProvider):
    """
    ElevenLabs TTS provider (stub implementation).

    This is prepared for future implementation but not used in MVP.
    """

    COST_PER_CHARACTER = 0.0001  # Approximate cost

    def __init__(self, api_key: str | None = None):
        """
        Initialize ElevenLabs provider.

        Args:
            api_key: ElevenLabs API key
        """
        self.api_key = api_key
        logger.info("elevenlabs_provider_initialized", mode="stub")

    async def synthesize(self, text: str, voice_id: str, **kwargs) -> str:
        """
        Synthesize speech from text.

        Args:
            text: Text to synthesize
            voice_id: Voice identifier
            **kwargs: Additional parameters

        Returns:
            Audio file URL

        Raises:
            NotImplementedError: TTS not implemented in MVP
        """
        logger.warning("tts_not_implemented", text_length=len(text), voice_id=voice_id)
        raise NotImplementedError(
            "TTS is not implemented in MVP. Videos will be generated without audio."
        )

    def estimate_cost(self, text: str) -> float:
        """
        Estimate cost for text synthesis.

        Args:
            text: Text to synthesize

        Returns:
            Estimated cost in USD
        """
        return len(text) * self.COST_PER_CHARACTER

