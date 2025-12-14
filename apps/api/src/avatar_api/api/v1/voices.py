"""Voice management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from avatar_api.api.schemas import VoiceCreate, VoiceResponse
from avatar_api.application.services import VoiceService
from avatar_api.dependencies import get_voice_service

router = APIRouter()


@router.post("", response_model=VoiceResponse, status_code=status.HTTP_201_CREATED)
async def create_voice(
    voice_data: VoiceCreate,
    service: VoiceService = Depends(get_voice_service),
) -> VoiceResponse:
    """Create a new voice configuration."""
    try:
        voice = await service.create_voice(
            name=voice_data.name,
            provider=voice_data.provider,
            provider_voice_id=voice_data.provider_voice_id,
            is_cloned=voice_data.is_cloned,
            clone_audio_url=voice_data.clone_audio_url,
            config=voice_data.config,
        )
        return VoiceResponse.model_validate(voice)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create voice: {str(e)}",
        )


@router.get("", response_model=list[VoiceResponse])
async def list_voices(
    skip: int = 0,
    limit: int = 100,
    service: VoiceService = Depends(get_voice_service),
) -> list[VoiceResponse]:
    """List all voices with pagination."""
    voices = await service.list_voices(skip=skip, limit=limit)
    return [VoiceResponse.model_validate(voice) for voice in voices]


@router.get("/{voice_id}", response_model=VoiceResponse)
async def get_voice(
    voice_id: str,
    service: VoiceService = Depends(get_voice_service),
) -> VoiceResponse:
    """Get voice by ID."""
    voice = await service.get_voice(voice_id)
    if not voice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Voice {voice_id} not found",
        )
    return VoiceResponse.model_validate(voice)


@router.delete("/{voice_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_voice(
    voice_id: str,
    service: VoiceService = Depends(get_voice_service),
) -> None:
    """Delete a voice."""
    deleted = await service.delete_voice(voice_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Voice {voice_id} not found",
        )

