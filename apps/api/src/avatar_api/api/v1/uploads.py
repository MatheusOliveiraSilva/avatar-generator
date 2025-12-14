"""Upload endpoints for avatar images."""

import os
from typing import Annotated, Any

import structlog
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from avatar_api.application.interfaces.repository import AgentRepository
from avatar_api.application.interfaces.storage import StorageProvider
from avatar_api.dependencies import get_agent_repository, get_storage_provider

logger = structlog.get_logger(__name__)

router = APIRouter()


@router.post("/agents/{agent_id}/images", status_code=status.HTTP_200_OK)
async def upload_agent_images(
    agent_id: str,
    files: Annotated[list[UploadFile], File(description="Image files to upload")],
    agent_repo: Annotated[AgentRepository, Depends(get_agent_repository)],
    storage: Annotated[StorageProvider, Depends(get_storage_provider)],
) -> dict[str, Any]:
    """
    Upload reference images for an avatar.

    Args:
        agent_id: ID of the agent
        files: List of image files to upload
        agent_repo: Agent repository dependency
        storage: Storage provider dependency

    Returns:
        dict: Confirmation with uploaded image URLs

    Raises:
        HTTPException: If agent not found or upload fails
    """
    # Validate agent exists
    agent = await agent_repo.get_by_id(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with id {agent_id} not found"
        )

    # Validate files
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files provided"
        )

    max_files = 10
    if len(files) > max_files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum {max_files} files allowed"
        )

    # Validate file types
    allowed_types = {"image/jpeg", "image/png", "image/jpg", "image/webp"}
    for file in files:
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type: {file.content_type}. Allowed: {allowed_types}"
            )

    uploaded_urls = []

    try:
        # Upload each file to storage
        for idx, file in enumerate(files):
            # Generate storage path
            file_extension = os.path.splitext(file.filename)[1] or ".jpg"
            object_key = f"agents/{agent_id}/photos/image_{idx}{file_extension}"

            # Read file content
            content = await file.read()

            # Upload to storage
            url = await storage.upload_file(
                file_data=content,
                bucket="avatar-assets",
                object_name=object_key,
                content_type=file.content_type or "image/jpeg"
            )

            uploaded_urls.append(url)
            logger.info(
                "image_uploaded",
                agent_id=agent_id,
                filename=file.filename,
                url=url
            )

        # Update agent with reference folder path
        agent.reference_images_folder = f"agents/{agent_id}/photos"
        agent.has_generated_images = False
        await agent_repo.update(agent)

        logger.info(
            "agent_images_uploaded",
            agent_id=agent_id,
            count=len(uploaded_urls)
        )

        return {
            "message": f"Successfully uploaded {len(uploaded_urls)} images",
            "agent_id": agent_id,
            "images": uploaded_urls
        }

    except Exception as e:
        logger.error(
            "image_upload_failed",
            agent_id=agent_id,
            error=str(e)
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload images: {str(e)}"
        ) from e

