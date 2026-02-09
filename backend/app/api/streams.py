"""Streams API endpoints."""

import asyncio
import logging
from typing import Optional, Dict
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from ..models.schemas import CreateStreamRequest, CreateStreamResponse, StreamStatus, Resolution
from ..state.stream_state import state_manager
from ..workers.frame_worker import FrameWorker

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/streams", tags=["streams"])

# Active workers and WebSocket connections
active_workers: Dict[str, FrameWorker] = {}
stream_tasks: Dict[str, asyncio.Task] = {}
active_connections: Dict[str, list] = {}  # stream_id -> list of WebSocket connections


@router.post("/create", response_model=CreateStreamResponse)
async def create_stream(request: CreateStreamRequest) -> CreateStreamResponse:
    """Create a new stream.
    
    Args:
        request: Stream creation request
        
    Returns:
        Stream ID
        
    Raises:
        HTTPException: If stream creation fails
    """
    try:
        # Create stream state
        stream_id = state_manager.create_stream(
            request.source_type,
            request.source_path,
            request.fps,
        )
        
        logger.info(f"Created stream {stream_id}: {request.source_path}")
        
        return CreateStreamResponse(stream_id=stream_id)
    
    except Exception as e:
        logger.error(f"Failed to create stream: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{stream_id}/stop")
async def stop_stream(stream_id: str) -> dict:
    """Stop a stream.
    
    Args:
        stream_id: Stream ID
        
    Returns:
        Status message
        
    Raises:
        HTTPException: If stream not found
    """
    if not state_manager.stream_exists(stream_id):
        raise HTTPException(status_code=404, detail="Stream not found")
    
    # Stop worker
    if stream_id in active_workers:
        active_workers[stream_id].stop()
        del active_workers[stream_id]
    
    # Cancel task
    if stream_id in stream_tasks:
        stream_tasks[stream_id].cancel()
        del stream_tasks[stream_id]
    
    # Update state
    state_manager.update_stream_status(stream_id, StreamStatus.STOPPED)
    state_manager.remove_stream(stream_id)
    
    logger.info(f"Stopped stream {stream_id}")
    
    return {"status": "stopped", "stream_id": stream_id}


@router.get("/{stream_id}")
async def get_stream(stream_id: str) -> dict:
    """Get stream state.
    
    Args:
        stream_id: Stream ID
        
    Returns:
        Stream state
        
    Raises:
        HTTPException: If stream not found
    """
    stream = state_manager.get_stream(stream_id)
    if not stream:
        raise HTTPException(status_code=404, detail="Stream not found")
    
    return stream.model_dump()


@router.websocket("/ws/{stream_id}")
async def websocket_endpoint(websocket: WebSocket, stream_id: str, mode: str = "stream"):
    """WebSocket endpoint for live stream.
    
    Args:
        websocket: WebSocket connection
        stream_id: Stream ID
        mode: 'stream' for live video, 'frame' for frame-by-frame
    """
    # Validate stream exists before accepting
    if not state_manager.stream_exists(stream_id):
        await websocket.close(code=1008, reason="Stream not found")
        return
    
    await websocket.accept()
    
    try:
        # Get stream configuration
        stream_state = state_manager.get_stream(stream_id)
        if not stream_state:
            await websocket.close(code=1008, reason="Stream not found")
            return
        
        # Store websocket connection
        if stream_id not in active_connections:
            active_connections[stream_id] = []
        active_connections[stream_id].append(websocket)
        
        # Get or create worker
        worker = active_workers.get(stream_id)
        if not worker:
            worker = FrameWorker(stream_id, stream_state.batch_size)
            active_workers[stream_id] = worker

        # Start processing based on mode
        if mode == "stream":
            await handle_stream_mode(websocket, stream_id, worker, stream_state)
        elif mode == "frame":
            await handle_frame_mode(websocket, stream_id, worker, stream_state)
        else:
            await websocket.close(code=1000, reason="Invalid mode")

    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        try:
            if stream_id in active_connections:
                try:
                    active_connections[stream_id].remove(websocket)
                except ValueError:
                    pass
            await websocket.close()
        except Exception:
            pass


async def handle_stream_mode(websocket: WebSocket, stream_id: str, worker: FrameWorker, stream_state):
    """Handle continuous streaming mode."""
    # Create websocket callback that sends to all connected clients
    async def websocket_send(message):
        """Send WebSocket message to all connected clients for this stream."""
        if stream_id in active_connections:
            disconnected = []
            for client in active_connections[stream_id]:
                try:
                    await client.send_json(message.model_dump())
                except Exception as e:
                    logger.debug(f"Failed to send to client: {e}")
                    disconnected.append(client)
            
            # Remove disconnected clients
            for client in disconnected:
                try:
                    active_connections[stream_id].remove(client)
                except ValueError:
                    pass

    # Start processing task if not already running
    if stream_id not in stream_tasks:
        async def process():
            await worker.process_stream(
                stream_state.source_path,
                stream_state.fps,
                Resolution.RES_640,
                websocket_send,
            )
        
        task = asyncio.create_task(process())
        stream_tasks[stream_id] = task

    # Keep connection alive
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for stream {stream_id}")


async def handle_frame_mode(websocket: WebSocket, stream_id: str, worker: FrameWorker, stream_state):
    """Handle frame-by-frame navigation mode."""
    frame_iterator = worker.process_stream_by_frame(
        stream_state.source_path,
        Resolution.RES_640,
    )

    try:
        # Send first frame
        first_frame = await anext(frame_iterator, None)
        if first_frame:
            await websocket.send_json(first_frame.model_dump())

        while True:
            message = await websocket.receive_json()
            command = message.get("command")

            if command == "next_frame":
                frame_data = await anext(frame_iterator, None)
                if frame_data:
                    await websocket.send_json(frame_data.model_dump())
                else:
                    # End of stream
                    await websocket.send_json({"status": "EOS"})
            # Add 'prev_frame' handling if possible (would require worker changes)

    except WebSocketDisconnect:
        logger.info(f"Frame mode WebSocket disconnected for stream {stream_id}")
    except Exception as e:
        logger.error(f"Error in frame mode: {e}")
