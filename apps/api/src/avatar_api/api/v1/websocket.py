"""WebSocket endpoints for real-time updates."""

import asyncio
import json
from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from redis.asyncio import Redis

from avatar_api.dependencies import get_redis_client

logger = structlog.get_logger(__name__)

router = APIRouter()


@router.websocket("/ws/jobs/{job_id}")
async def job_progress_websocket(
    websocket: WebSocket,
    job_id: str,
    redis: Annotated[Redis, Depends(get_redis_client)],
) -> None:
    """
    WebSocket endpoint for job progress updates.

    Clients connect to this endpoint to receive real-time progress updates
    for a specific job. The backend publishes progress events to Redis,
    and this endpoint forwards them to connected clients.

    Args:
        websocket: WebSocket connection
        job_id: ID of the job to monitor
        redis: Redis client dependency

    Message format:
        {
            "step": "script_generation" | "image_generation" | "video_generation" | "completed" | "failed",
            "progress": 0.0-1.0,
            "message": "Human readable message",
            "data": {...}  # Optional additional data
        }
    """
    await websocket.accept()

    logger.info("websocket_connected", job_id=job_id)

    try:
        # Create a pub/sub connection
        pubsub = redis.pubsub()
        channel = f"job_progress:{job_id}"
        await pubsub.subscribe(channel)

        # Send initial connection confirmation
        await websocket.send_json({
            "step": "connected",
            "progress": 0.0,
            "message": f"Connected to job {job_id}",
        })

        # Listen for progress updates and forward to websocket
        while True:
            # Check for messages from Redis with a timeout
            try:
                message = await asyncio.wait_for(
                    pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0),
                    timeout=30.0
                )

                if message and message["type"] == "message":
                    # Parse and forward the progress update
                    try:
                        data = json.loads(message["data"])
                        await websocket.send_json(data)

                        logger.debug(
                            "progress_forwarded",
                            job_id=job_id,
                            step=data.get("step")
                        )

                        # If job completed or failed, close connection
                        if data.get("step") in ["completed", "failed"]:
                            logger.info(
                                "job_finished",
                                job_id=job_id,
                                status=data.get("step")
                            )
                            break

                    except json.JSONDecodeError:
                        logger.error(
                            "invalid_progress_message",
                            job_id=job_id,
                            data=message["data"]
                        )

            except asyncio.TimeoutError:
                # Send keepalive ping
                await websocket.send_json({
                    "step": "ping",
                    "progress": None,
                    "message": "keepalive",
                })

    except WebSocketDisconnect:
        logger.info("websocket_disconnected", job_id=job_id)

    except Exception as e:
        logger.error(
            "websocket_error",
            job_id=job_id,
            error=str(e),
            exc_info=True
        )

    finally:
        # Cleanup
        try:
            await pubsub.unsubscribe(channel)
            await pubsub.close()
        except Exception as e:
            logger.error("pubsub_cleanup_error", error=str(e))

