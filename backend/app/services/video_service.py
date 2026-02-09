"""Video processing service using FFmpeg."""

import asyncio
import subprocess
import logging
from typing import Optional, AsyncGenerator
import numpy as np
import cv2

logger = logging.getLogger(__name__)


class VideoService:
    """Handles video ingestion and frame extraction using FFmpeg."""
    
    @staticmethod
    def build_ffmpeg_command(
        input_path: str,
        fps: int = 5,
        width: int = 640,
        height: int = 640,
    ) -> list:
        """Build FFmpeg command for frame extraction.
        
        Args:
            input_path: Path to input video (file or gs:// path)
            fps: Frames per second
            width: Output width
            height: Output height
            
        Returns:
            FFmpeg command as list
        """
        # For GCS paths, may need gsutil or other handling
        # For MVP, assume local files or pre-downloaded
        return [
            "ffmpeg",
            "-i", input_path,
            "-vf", f"fps={fps},scale={width}:{height}",
            "-pix_fmt", "rgb24",
            "-f", "rawvideo",
            "-",
        ]
    
    @staticmethod
    async def extract_frames(
        input_path: str,
        fps: int = 5,
        width: int = 640,
        height: int = 640,
    ) -> AsyncGenerator[Optional[np.ndarray], None]:
        """Extract frames from video using FFmpeg.
        
        Args:
            input_path: Path to input video
            fps: Frames per second
            width: Output width
            height: Output height
            
        Yields:
            Frame as numpy array or None on error
        """
        cmd = VideoService.build_ffmpeg_command(input_path, fps, width, height)
        logger.info(f"Starting frame extraction: {' '.join(cmd)}")
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            
            frame_size = width * height * 3  # RGB
            frame_count = 0
            
            while True:
                try:
                    # Read frame data from FFmpeg output
                    frame_data = await asyncio.wait_for(
                        process.stdout.readexactly(frame_size), 
                        timeout=10.0
                    )
                    
                    if not frame_data:
                        break
                    
                    # Convert to numpy array
                    frame = np.frombuffer(frame_data, dtype=np.uint8).reshape(
                        (height, width, 3)
                    )
                    
                    frame_count += 1
                    yield frame
                    
                    # Yield control to allow other tasks to run
                    await asyncio.sleep(0)
                
                except asyncio.TimeoutError:
                    logger.warning(f"Timeout waiting for frame {frame_count}")
                    break
                except asyncio.IncompleteReadError as e:
                    logger.info(f"Frame extraction complete. Extracted {frame_count} frames")
                    break
        
        except Exception as e:
            logger.error(f"Error extracting frames from {input_path}: {e}", exc_info=True)
            # Check if file exists
            import os
            if not os.path.exists(input_path):
                logger.error(f"File not found: {input_path}")
            yield None
        finally:
            try:
                process.terminate()
                await process.wait()
            except Exception:
                pass
    
    @staticmethod
    def frame_to_jpeg(frame: np.ndarray, quality: int = 85) -> bytes:
        """Convert frame to JPEG bytes.
        
        Args:
            frame: Frame as numpy array (RGB format from FFmpeg)
            quality: JPEG quality (0-100)
            
        Returns:
            JPEG bytes
        """
        # Convert RGB to BGR for OpenCV
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        success, buffer = cv2.imencode(".jpg", frame_bgr, [cv2.IMWRITE_JPEG_QUALITY, quality])
        if success:
            return buffer.tobytes()
        return b""


# Global video service instance
video_service = VideoService()
