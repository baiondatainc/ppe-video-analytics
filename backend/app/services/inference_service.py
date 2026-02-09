"""Inference orchestration service."""

import asyncio
import logging
from typing import List, Optional
from ..models.schemas import Detection
from .vertex_client import get_vertex_client

logger = logging.getLogger(__name__)


class InferenceService:
    """Orchestrates inference operations."""
    
    def __init__(self, batch_size: int = 8, confidence_threshold: float = 0.5):
        """Initialize inference service.
        
        Args:
            batch_size: Number of frames to batch for inference
            confidence_threshold: Minimum confidence threshold for detections
        """
        self.batch_size = batch_size
        self.confidence_threshold = confidence_threshold
    
    async def infer_batch(
        self,
        image_batch: List[bytes],
    ) -> List[List[Detection]]:
        """Run inference on a batch of images.
        
        Args:
            image_batch: List of image bytes (JPEG)
            
        Returns:
            List of detection lists (one per image)
        """
        results = []
        
        try:
            vertex_client = get_vertex_client()
            
            # Run inference on each image concurrently
            tasks = [
                vertex_client.predict(image_bytes, self.confidence_threshold)
                for image_bytes in image_batch
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=False)
        
        except Exception as e:
            logger.error(f"Batch inference failed: {e}")
            # Return empty detections for failed batch
            results = [[] for _ in image_batch]
        
        return results
    
    async def infer_single(self, image_bytes: bytes) -> List[Detection]:
        """Run inference on a single image.
        
        Args:
            image_bytes: Image bytes (JPEG)
            
        Returns:
            List of detections
        """
        try:
            vertex_client = get_vertex_client()
            return await vertex_client.predict(image_bytes, self.confidence_threshold)
        except Exception as e:
            logger.error(f"Single inference failed: {e}")
            return []


# Global inference service instance
inference_service: Optional[InferenceService] = None


def init_inference_service(
    batch_size: int = 8,
    confidence_threshold: float = 0.5,
) -> InferenceService:
    """Initialize global inference service.
    
    Args:
        batch_size: Batch size for inference
        confidence_threshold: Confidence threshold
        
    Returns:
        Initialized InferenceService
    """
    global inference_service
    inference_service = InferenceService(batch_size, confidence_threshold)
    return inference_service


def get_inference_service() -> InferenceService:
    """Get the global inference service.
    
    Returns:
        InferenceService instance
        
    Raises:
        RuntimeError: If service not initialized
    """
    if inference_service is None:
        raise RuntimeError("Inference service not initialized. Call init_inference_service first.")
    return inference_service
