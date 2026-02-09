"""Frame processing worker for continuous stream processing."""

import asyncio
import base64
import logging
import time
from typing import Optional, Callable, List, AsyncGenerator

import numpy as np

from ..models.schemas import WebSocketMessage, PPEStatus, Resolution, StreamStatus
from ..services.video_service import video_service
from ..services.inference_service import get_inference_service
from ..services.ppe_rules import ppe_rule_engine
from ..state.stream_state import state_manager

logger = logging.getLogger(__name__)


class FrameWorker:
    """Worker for processing frames from video streams."""
    
    def __init__(self, stream_id: str, batch_size: int = 8):
        """Initialize frame worker.
        
        Args:
            stream_id: Stream ID
            batch_size: Frames to batch before inference
        """
        self.stream_id = stream_id
        self.batch_size = batch_size
        self.is_running = False
        self.frame_buffer = []
        self.frame_times = []
        self._stop_event = asyncio.Event()
    
    async def process_stream(
        self,
        source_path: str,
        fps: int = 5,
        resolution: Resolution = Resolution.RES_640,
        websocket_callback: Optional[Callable] = None,
    ) -> None:
        """Process a video stream continuously."""
        logger.info(f"Starting stream processing for {self.stream_id}")
        state_manager.update_stream_status(self.stream_id, StreamStatus.RUNNING)
        
        width, height = map(int, resolution.value.split('x'))
        inference_service = get_inference_service()
        
        try:
            async for frame in video_service.extract_frames(source_path, fps, width, height):
                if self._stop_event.is_set():
                    break
                
                if frame is not None:
                    self.frame_buffer.append(frame)
                    state_manager.increment_frame_count(self.stream_id)
                    
                    if len(self.frame_buffer) >= self.batch_size:
                        await self._process_batch(width, height, fps, websocket_callback, inference_service)
            
            # Process any remaining frames
            if self.frame_buffer:
                await self._process_batch(width, height, fps, websocket_callback, inference_service)

        except Exception as e:
            logger.error(f"Error processing stream {self.stream_id}: {e}")
            state_manager.update_stream_status(self.stream_id, StreamStatus.ERROR)
        finally:
            logger.info(f"Stream {self.stream_id} processing complete")
            state_manager.update_stream_status(self.stream_id, StreamStatus.STOPPED)

    async def process_stream_by_frame(
        self,
        source_path: str,
        resolution: Resolution = Resolution.RES_640,
    ) -> AsyncGenerator[WebSocketMessage, None]:
        """Process a video stream frame by frame."""
        logger.info(f"Starting frame-by-frame processing for {self.stream_id}")
        state_manager.update_stream_status(self.stream_id, StreamStatus.RUNNING)
        
        width, height = map(int, resolution.value.split('x'))
        inference_service = get_inference_service()
        
        try:
            async for frame in video_service.extract_frames(source_path, 1, width, height):
                if self._stop_event.is_set():
                    break
                
                if frame is not None:
                    start_time = time.time()
                    
                    # Perform inference
                    image_bytes = video_service.frame_to_jpeg(frame)
                    detections = await inference_service.infer_single(image_bytes)
                    
                    # Evaluate PPE rules
                    ppe_status, violation_count = ppe_rule_engine.evaluate(self.stream_id, detections)
                    state_manager.update_violations(self.stream_id, violation_count)
                    
                    # Measure latency and FPS
                    latency = (time.time() - start_time) * 1000
                    
                    # Yield frame data
                    yield WebSocketMessage(
                        frame=base64.b64encode(image_bytes).decode(),
                        detections=detections,
                        ppe_status=ppe_status,
                        latency_ms=latency,
                        fps=0, # FPS is not applicable in frame mode
                        timestamp=time.time(),
                    )

        except Exception as e:
            logger.error(f"Error in frame-by-frame processing for {self.stream_id}: {e}")
            state_manager.update_stream_status(self.stream_id, StreamStatus.ERROR)
        finally:
            logger.info(f"Frame-by-frame processing for {self.stream_id} complete")
            state_manager.update_stream_status(self.stream_id, StreamStatus.STOPPED)
    
    async def _process_batch(
        self,
        width: int,
        height: int,
        fps: int,
        websocket_callback: Optional[Callable],
        inference_service,
    ) -> None:
        """Process a batch of frames.
        
        Args:
            width: Frame width
            height: Frame height
            fps: Frames per second
            websocket_callback: WebSocket callback
            inference_service: Inference service instance
        """
        if not self.frame_buffer:
            return
        
        batch_start = time.time()
        
        # Convert frames to JPEG
        jpeg_batch = [
            video_service.frame_to_jpeg(frame) for frame in self.frame_buffer
        ]
        
        # Run inference
        detection_batch = await inference_service.infer_batch(jpeg_batch)
        
        # Process results
        for i, (jpeg_bytes, detections) in enumerate(zip(jpeg_batch, detection_batch)):
            inference_latency = (time.time() - batch_start) * 1000
            
            # Evaluate PPE rules
            ppe_status, violation_frames = ppe_rule_engine.evaluate(
                self.stream_id, detections
            )
            
            # Update stream state
            state_manager.increment_frame_count(self.stream_id)
            if ppe_status != PPEStatus.COMPLIANT:
                state_manager.update_violations(self.stream_id, violation_frames)
            
            # Create WebSocket message
            message = WebSocketMessage(
                frame=base64.b64encode(jpeg_bytes).decode(),
                detections=detections,
                ppe_status=ppe_status,
                latency_ms=int(inference_latency),
                fps=fps,
                timestamp=time.time(),
            )
            
            # Send via WebSocket
            if websocket_callback:
                try:
                    await websocket_callback(message)
                except Exception as e:
                    logger.error(f"WebSocket send error: {e}")
        
        # Clear buffer
        self.frame_buffer.clear()
        self.frame_times = [t for t in self.frame_times if t > batch_start - 1]
    
    def stop(self) -> None:
        """Stop stream processing."""
        self._stop_event.set()
        self.is_running = False
    
    def get_fps(self) -> float:
        """Calculate current FPS from frame times.
        
        Returns:
            Frames per second
        """
        if len(self.frame_times) < 2:
            return 0.0
        
        time_span = self.frame_times[-1] - self.frame_times[0]
        if time_span <= 0:
            return 0.0
        
        return len(self.frame_times) / time_span
