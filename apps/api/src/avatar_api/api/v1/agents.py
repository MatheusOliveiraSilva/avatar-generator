"""Agent management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status

from avatar_api.api.schemas import AgentCreate, AgentResponse, AgentUpdate
from avatar_api.application.services import AgentService
from avatar_api.dependencies import get_agent_service

router = APIRouter()


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreate,
    service: AgentService = Depends(get_agent_service),
) -> AgentResponse:
    """
    Create a new agent.

    Expects JSON body with name and personality_description.
    """
    try:
        agent = await service.create_agent(
            name=agent_data.name,
            personality_description=agent_data.personality_description,
            reference_images_folder=agent_data.reference_images_folder,
        )

        return AgentResponse.model_validate(agent)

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
        personality_description=update_data.personality_description,
        reference_images_folder=update_data.reference_images_folder,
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

