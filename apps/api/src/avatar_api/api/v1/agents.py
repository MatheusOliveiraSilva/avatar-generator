"""Agent management endpoints."""

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from avatar_api.api.schemas import AgentCreate, AgentResponse, AgentUpdate
from avatar_api.application.services import AgentService
from avatar_api.dependencies import get_agent_service

router = APIRouter()


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    name: str = Form(...),
    persona_prompt: str = Form(...),
    catchphrases: str = Form("[]"),  # JSON array as string
    content_rules: str = Form("{}"),  # JSON object as string
    default_background: str | None = Form(None),
    default_voice_id: str | None = Form(None),
    reference_images: list[UploadFile] = File(default=[]),
    service: AgentService = Depends(get_agent_service),
) -> AgentResponse:
    """
    Create a new agent with optional reference images.

    Accepts multipart/form-data for file uploads.
    """
    import json

    try:
        # Parse JSON fields
        catchphrases_list = json.loads(catchphrases) if catchphrases else []
        content_rules_dict = json.loads(content_rules) if content_rules else {}

        # Process uploaded images
        image_files = []
        if reference_images:
            for upload_file in reference_images:
                content = await upload_file.read()
                image_files.append((content, upload_file.filename or "image.png"))

        agent = await service.create_agent(
            name=name,
            persona_prompt=persona_prompt,
            catchphrases=catchphrases_list,
            content_rules=content_rules_dict,
            default_background=default_background,
            default_voice_id=default_voice_id,
            reference_images=image_files if image_files else None,
        )

        return AgentResponse.model_validate(agent)

    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid JSON in form fields: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create agent: {str(e)}",
        )


@router.get("", response_model=list[AgentResponse])
async def list_agents(
    skip: int = 0,
    limit: int = 100,
    service: AgentService = Depends(get_agent_service),
) -> list[AgentResponse]:
    """List all agents with pagination."""
    agents = await service.list_agents(skip=skip, limit=limit)
    return [AgentResponse.model_validate(agent) for agent in agents]


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: str,
    service: AgentService = Depends(get_agent_service),
) -> AgentResponse:
    """Get agent by ID."""
    agent = await service.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found",
        )
    return AgentResponse.model_validate(agent)


@router.put("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    update_data: AgentUpdate,
    service: AgentService = Depends(get_agent_service),
) -> AgentResponse:
    """Update an existing agent."""
    agent = await service.update_agent(
        agent_id=agent_id,
        name=update_data.name,
        persona_prompt=update_data.persona_prompt,
        catchphrases=update_data.catchphrases,
        content_rules=update_data.content_rules,
        default_background=update_data.default_background,
        default_voice_id=update_data.default_voice_id,
    )

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found",
        )

    return AgentResponse.model_validate(agent)


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: str,
    service: AgentService = Depends(get_agent_service),
) -> None:
    """Delete an agent."""
    deleted = await service.delete_agent(agent_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found",
        )

