"""Gemini script generation provider."""

import google.generativeai as genai
import structlog

from avatar_api.application.interfaces.script_provider import ScriptGenerationProvider
from avatar_api.config import get_settings

logger = structlog.get_logger(__name__)

settings = get_settings()


class GeminiScriptProvider(ScriptGenerationProvider):
    """Gemini 2.5 Flash implementation for script generation."""

    def __init__(self, api_key: str | None = None):
        """
        Initialize Gemini script provider.

        Args:
            api_key: Gemini API key (defaults to settings)
        """
        self.api_key = api_key or settings.gemini_api_key
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')

    async def generate_script(
        self,
        personality: str,
        theme: str,
        background: str,
        duration_seconds: int = 30,
    ) -> str:
        """
        Generate a video script using Gemini.

        Args:
            personality: Description of the avatar's personality, accent, and mannerisms
            theme: Theme/topic for the video
            background: Background/setting description
            duration_seconds: Target duration in seconds

        Returns:
            Generated script text
        """
        prompt = f"""Você é um roteirista especializado em vídeos curtos para redes sociais (TikTok, Reels, Shorts).

Crie um roteiro para um vídeo de aproximadamente {duration_seconds} segundos.

Personagem:
{personality}

Tema do vídeo:
{theme}

Cenário/Fundo:
{background}

Instruções:
1. O roteiro deve ser energético, cativante e autêntico
2. Incorpore a personalidade, sotaque e tiques do personagem naturalmente
3. Mantenha uma narrativa clara com início, meio e fim
4. Use linguagem coloquial e próxima do público
5. O texto deve ser falado em tom natural, como uma conversa
6. Não inclua descrições de ações ou movimentos, apenas o texto falado
7. Não use marcações de tempo ou numeração
8. Retorne APENAS o texto que será falado, sem formatação adicional

Roteiro:"""

        try:
            response = self.model.generate_content(prompt)
            script = response.text.strip()

            logger.info(
                "script_generated",
                theme=theme[:50],
                script_length=len(script)
            )

            return script

        except Exception as e:
            logger.error(
                "script_generation_failed",
                error=str(e),
                theme=theme[:50]
            )
            raise RuntimeError(f"Failed to generate script: {str(e)}") from e

