"""Health check endpoint."""

import time
import logging
from fastapi import APIRouter
from ..models.schemas import HealthResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint.
    
    Returns:
        Health status
    """
    return HealthResponse(
        status="healthy",
        version="0.1.0",
        timestamp=time.time(),
    )
