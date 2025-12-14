"""Main API v1 router."""

from fastapi import APIRouter

from avatar_api.api.v1 import agents, health, jobs, uploads, websocket

api_router = APIRouter()

# Include sub-routers
api_router.include_router(health.router, prefix="/health", tags=["Health"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agents"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
api_router.include_router(uploads.router, tags=["Uploads"])
api_router.include_router(websocket.router, tags=["WebSocket"])
