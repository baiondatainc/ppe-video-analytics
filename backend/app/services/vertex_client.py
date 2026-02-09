"""Vertex AI integration for model inference."""

import logging
import base64
import os
from typing import List, Dict, Any, Optional
from ..models.schemas import Detection

logger = logging.getLogger(__name__)

# Lazy imports - only load if actually using Vertex AI
aiplatform = None
VERTEX_ENABLED = os.getenv("ENABLE_VERTEX_AI", "false").lower() == "true"

if VERTEX_ENABLED:
    try:
        import google.cloud.aiplatform as aiplatform
    except ImportError:
        logger.warning("google-cloud-aiplatform not available, using mock mode")
        aiplatform = None


class VertexAIClient:
    """Client for Vertex AI inference."""
    
    def __init__(
        self,
        project_id: str,
        location: str = "us-central1",
        endpoint_id: Optional[str] = None,
    ):
        """Initialize Vertex AI client.
        
        Args:
            project_id: GCP project ID
            location: GCP region
            endpoint_id: Vertex AI endpoint ID (optional for MVP)
        """
        self.project_id = project_id
        self.location = location
        self.endpoint_id = endpoint_id
        self.endpoint = None
        
        # Initialize Vertex AI only if enabled and available
        if aiplatform:
            try:
                aiplatform.init(project=project_id, location=location)
                logger.info("Vertex AI initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize Vertex AI: {e}, using mock mode")
        
        # Initialize endpoint if provided
        if endpoint_id:
            self._initialize_endpoint()
    
    def _initialize_endpoint(self) -> None:
        """Initialize the Vertex AI endpoint."""
        if not aiplatform:
            logger.warning("Vertex AI not available, skipping endpoint initialization")
            return
            
        try:
            self.endpoint = aiplatform.Endpoint(self.endpoint_id)
            logger.info(f"Connected to Vertex AI endpoint: {self.endpoint_id}")
        except Exception as e:
            logger.warning(f"Failed to initialize endpoint: {e}, using mock mode")
    
    async def predict(
        self,
        image_bytes: bytes,
        confidence_threshold: float = 0.5,
    ) -> List[Detection]:
        """Run inference on an image.
        
        Args:
            image_bytes: Image bytes (JPEG)
            confidence_threshold: Minimum confidence threshold
            
        Returns:
            List of detections
        """
        if not self.endpoint:
            # Mock implementation for MVP
            return self._mock_predict(image_bytes)
        
        try:
            # Encode image to base64
            image_b64 = base64.b64encode(image_bytes).decode()
            
            # Prepare request
            instances = [{"image": image_b64}]
            
            # Call endpoint
            response = self.endpoint.predict(instances=instances)
            
            # Parse predictions
            detections = self._parse_predictions(response.predictions)
            
            # Filter by confidence
            return [d for d in detections if d.confidence >= confidence_threshold]
        
        except Exception as e:
            logger.error(f"Inference error: {e}")
            return []
    
    @staticmethod
    def _parse_predictions(predictions: Any) -> List[Detection]:
        """Parse model predictions to Detection objects.
        
        Expected format from YOLO-style detector:
        {
            "detections": [
                {
                    "class": "helmet",
                    "confidence": 0.9,
                    "bbox": [x1, y1, x2, y2]
                }
            ]
        }
        
        Args:
            predictions: Raw predictions from endpoint
            
        Returns:
            List of Detection objects
        """
        detections = []
        
        try:
            if isinstance(predictions, dict) and "detections" in predictions:
                for det in predictions["detections"]:
                    detection = Detection(
                        class_name=det.get("class", "unknown"),
                        confidence=float(det.get("confidence", 0.0)),
                        bbox=det.get("bbox", [0, 0, 0, 0]),
                    )
                    detections.append(detection)
            elif isinstance(predictions, list):
                for det in predictions:
                    if isinstance(det, dict):
                        detection = Detection(
                            class_name=det.get("class", "unknown"),
                            confidence=float(det.get("confidence", 0.0)),
                            bbox=det.get("bbox", [0, 0, 0, 0]),
                        )
                        detections.append(detection)
        except Exception as e:
            logger.error(f"Error parsing predictions: {e}")
        
        return detections
    
    @staticmethod
    def _mock_predict(image_bytes: bytes) -> List[Detection]:
        """Mock prediction for MVP/testing.
        
        Args:
            image_bytes: Image bytes
            
        Returns:
            Mock detections
        """
        # Simple mock: return random detections
        return [
            Detection(
                class_name="person",
                confidence=0.95,
                bbox=[10, 20, 100, 200],
            ),
            Detection(
                class_name="helmet",
                confidence=0.92,
                bbox=[20, 25, 95, 80],
            ),
            Detection(
                class_name="vest",
                confidence=0.88,
                bbox=[20, 90, 95, 180],
            ),
        ]


# Global Vertex AI client instance (initialized in main)
vertex_client: Optional[VertexAIClient] = None


def init_vertex_client(
    project_id: str,
    location: str = "us-central1",
    endpoint_id: Optional[str] = None,
) -> VertexAIClient:
    """Initialize global Vertex AI client.
    
    Args:
        project_id: GCP project ID
        location: GCP region
        endpoint_id: Vertex AI endpoint ID
        
    Returns:
        Initialized VertexAIClient
    """
    global vertex_client
    vertex_client = VertexAIClient(project_id, location, endpoint_id)
    return vertex_client


def get_vertex_client() -> VertexAIClient:
    """Get the global Vertex AI client.
    
    Returns:
        VertexAIClient instance
        
    Raises:
        RuntimeError: If client not initialized
    """
    if vertex_client is None:
        raise RuntimeError("Vertex AI client not initialized. Call init_vertex_client first.")
    return vertex_client
