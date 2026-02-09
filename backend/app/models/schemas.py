"""Data models and schemas for PPE detection system."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class SourceType(str, Enum):
    """Video source types."""
    FILE = "file"
    GCS = "gcs"


class Resolution(str, Enum):
    """Supported resolutions."""
    RES_320 = "320x320"
    RES_480 = "480x480"
    RES_640 = "640x640"
    RES_720 = "720x720"


class PPEStatus(str, Enum):
    """PPE compliance status."""
    COMPLIANT = "COMPLIANT"
    HELMET_VIOLATION = "HELMET_VIOLATION"
    VEST_VIOLATION = "VEST_VIOLATION"


class StreamStatus(str, Enum):
    """Stream lifecycle status."""
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    STOPPING = "STOPPING"
    STOPPED = "STOPPED"
    ERROR = "ERROR"


class CreateStreamRequest(BaseModel):
    """Request to create a new stream."""
    source_type: SourceType
    source_path: str
    fps: int = Field(default=5, ge=1, le=30)
    resolution: Resolution = Resolution.RES_640


class CreateStreamResponse(BaseModel):
    """Response after creating a stream."""
    stream_id: str


class Detection(BaseModel):
    """A single detection from the model."""
    class_name: str  # helmet, vest, person
    confidence: float = Field(ge=0.0, le=1.0)
    bbox: List[float]  # [x1, y1, x2, y2]


class WebSocketMessage(BaseModel):
    """WebSocket message sent to frontend."""
    frame: str  # base64 jpeg
    detections: List[Detection]
    ppe_status: PPEStatus
    latency_ms: int
    fps: float
    timestamp: float


class StreamState(BaseModel):
    """Current state of a stream."""
    stream_id: str
    status: StreamStatus
    fps: int
    batch_size: int
    active_violations: int
    source_type: SourceType
    source_path: str
    created_at: float
    frame_count: int = 0
    violation_count: int = 0


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: float
