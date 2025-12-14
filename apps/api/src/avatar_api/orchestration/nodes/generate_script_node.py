"""Script generation node."""

import google.generativeai as genai

from avatar_api.config import get_settings
from avatar_api.orchestration.state import PipelineState
from avatar_api.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


async def generate_script_node(state: PipelineState) -> PipelineState:
    """
    Generate video script using Gemini.

    Args:
        state: Current pipeline state

    Returns:
        Updated state with generated script
    """
    logger.info("generate_script_started", job_id=state["job_id"])

    try:
        # Configure Gemini
        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel("gemini-2.0-flash-exp")

        # Build script generation prompt
        prompt = _build_script_prompt(
            theme=state["theme_prompt"],
            persona=state.get("persona_prompt", ""),
            background=state.get("background_prompt"),
        )

        # Generate script
        logger.info("calling_gemini_for_script", job_id=state["job_id"])
        response = model.generate_content(prompt)
        script = response.text

        # Update state
        state["script"] = script
        state["current_step"] = "generate_script"

        logger.info(
            "generate_script_complete",
            job_id=state["job_id"],
            script_length=len(script),
        )

        return state

    except Exception as e:
        logger.error("generate_script_failed", job_id=state["job_id"], error=str(e))
        state["error"] = f"Script generation failed: {str(e)}"
        return state


def _build_script_prompt(theme: str, persona: str, background: str | None) -> str:
    """Build script generation prompt."""
    prompt = f"""You are a creative scriptwriter for short-form social media videos (15 seconds).

Character Persona: {persona}

Theme/Topic: {theme}

"""
    if background:
        prompt += f"Background/Setting: {background}\n\n"

    prompt += """Requirements:
- Duration: Exactly 15 seconds when spoken
- Format: Engaging, conversational tone
- Structure: Hook (2s) → Content (10s) → Call-to-action (3s)
- Style: Natural, energetic, suitable for TikTok/Reels
- Length: ~35-45 words

Write ONLY the script text, no stage directions or descriptions.
"""

    return prompt

