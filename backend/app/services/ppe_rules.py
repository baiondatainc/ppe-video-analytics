"""PPE rule evaluation engine."""

from typing import List, Tuple
from ..models.schemas import Detection, PPEStatus


class PPERuleEngine:
    """Evaluates PPE compliance rules."""
    
    def __init__(self, violation_threshold: int = 3):
        """Initialize PPE rule engine.
        
        Args:
            violation_threshold: Number of frames violation must persist
        """
        self.violation_threshold = violation_threshold
        self.violation_history: dict = {}  # stream_id -> violation counts
    
    def evaluate(
        self,
        stream_id: str,
        detections: List[Detection],
        confidence_threshold: float = 0.5,
    ) -> Tuple[PPEStatus, int]:
        """Evaluate PPE compliance.
        
        Rules:
        - If person detected AND helmet missing → HELMET_VIOLATION
        - If person detected AND vest missing → VEST_VIOLATION
        - Else → COMPLIANT
        
        Args:
            stream_id: Stream ID for violation tracking
            detections: List of detections from model
            confidence_threshold: Minimum confidence to consider a detection
            
        Returns:
            (PPE status, number of frames with violations)
        """
        # Filter detections by confidence
        valid_detections = [
            d for d in detections if d.confidence >= confidence_threshold
        ]
        
        # Extract class names
        class_names = {d.class_name.lower() for d in valid_detections}
        
        # Check for persons
        has_person = "person" in class_names
        
        if not has_person:
            # No persons detected, compliant
            self._reset_violations(stream_id)
            return PPEStatus.COMPLIANT, 0
        
        # Check for PPE
        has_helmet = "helmet" in class_names
        has_vest = "vest" in class_names
        
        # Determine violation status
        if not has_helmet:
            status = PPEStatus.HELMET_VIOLATION
        elif not has_vest:
            status = PPEStatus.VEST_VIOLATION
        else:
            status = PPEStatus.COMPLIANT
        
        # Track violation persistence
        violation_count = self._track_violation(stream_id, status)
        
        return status, violation_count
    
    def _track_violation(self, stream_id: str, status: PPEStatus) -> int:
        """Track violation persistence across frames.
        
        Args:
            stream_id: Stream ID
            status: Current PPE status
            
        Returns:
            Number of consecutive frames with violations
        """
        if stream_id not in self.violation_history:
            self.violation_history[stream_id] = {"current": 0, "last_status": None}
        
        history = self.violation_history[stream_id]
        
        if status != PPEStatus.COMPLIANT:
            # Increment violation counter
            if history["last_status"] == status:
                history["current"] += 1
            else:
                history["current"] = 1
                history["last_status"] = status
        else:
            # Reset on compliance
            history["current"] = 0
            history["last_status"] = None
        
        return history["current"]
    
    def _reset_violations(self, stream_id: str) -> None:
        """Reset violation tracking for stream.
        
        Args:
            stream_id: Stream ID
        """
        if stream_id in self.violation_history:
            del self.violation_history[stream_id]
    
    def clear_stream(self, stream_id: str) -> None:
        """Clear history for a stream.
        
        Args:
            stream_id: Stream ID
        """
        self._reset_violations(stream_id)


# Global rule engine instance
ppe_rule_engine = PPERuleEngine()
