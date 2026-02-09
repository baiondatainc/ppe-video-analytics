"""Stream state management."""

import time
import uuid
from typing import Dict, Optional
from ..models.schemas import StreamState, StreamStatus, SourceType


class StreamStateManager:
    """Manages active stream states."""
    
    def __init__(self):
        """Initialize state manager."""
        self.streams: Dict[str, StreamState] = {}
    
    def create_stream(
        self,
        source_type: SourceType,
        source_path: str,
        fps: int,
        batch_size: int = 8,
    ) -> str:
        """Create a new stream state.
        
        Args:
            source_type: Type of video source
            source_path: Path to video source
            fps: Frames per second
            batch_size: Inference batch size
            
        Returns:
            Stream ID
        """
        stream_id = str(uuid.uuid4())
        self.streams[stream_id] = StreamState(
            stream_id=stream_id,
            status=StreamStatus.STARTING,
            fps=fps,
            batch_size=batch_size,
            active_violations=0,
            source_type=source_type,
            source_path=source_path,
            created_at=time.time(),
            frame_count=0,
            violation_count=0,
        )
        return stream_id
    
    def get_stream(self, stream_id: str) -> Optional[StreamState]:
        """Get stream state.
        
        Args:
            stream_id: Stream ID
            
        Returns:
            Stream state or None if not found
        """
        return self.streams.get(stream_id)
    
    def update_stream_status(self, stream_id: str, status: StreamStatus) -> bool:
        """Update stream status.
        
        Args:
            stream_id: Stream ID
            status: New status
            
        Returns:
            True if updated, False if stream not found
        """
        stream = self.streams.get(stream_id)
        if stream:
            stream.status = status
            return True
        return False
    
    def increment_frame_count(self, stream_id: str) -> bool:
        """Increment frame count for a stream.
        
        Args:
            stream_id: Stream ID
            
        Returns:
            True if updated, False if stream not found
        """
        stream = self.streams.get(stream_id)
        if stream:
            stream.frame_count += 1
            return True
        return False
    
    def update_violations(self, stream_id: str, violation_count: int) -> bool:
        """Update violation counts.
        
        Args:
            stream_id: Stream ID
            violation_count: Number of active violations
            
        Returns:
            True if updated, False if stream not found
        """
        stream = self.streams.get(stream_id)
        if stream:
            stream.active_violations = violation_count
            stream.violation_count += 1
            return True
        return False
    
    def remove_stream(self, stream_id: str) -> bool:
        """Remove a stream from state.
        
        Args:
            stream_id: Stream ID
            
        Returns:
            True if removed, False if not found
        """
        if stream_id in self.streams:
            del self.streams[stream_id]
            return True
        return False
    
    def get_all_streams(self) -> Dict[str, StreamState]:
        """Get all active streams.
        
        Returns:
            Dictionary of stream IDs to states
        """
        return dict(self.streams)
    
    def stream_exists(self, stream_id: str) -> bool:
        """Check if stream exists.
        
        Args:
            stream_id: Stream ID
            
        Returns:
            True if exists
        """
        return stream_id in self.streams


# Global state manager instance
state_manager = StreamStateManager()
