"""
Wavespeed AI Video Generation Tools

This module provides tools for generating videos using Wavespeed AI (Alibaba Wan 2.5) API.
Videos are generated from text prompts.
"""

import os
import json
import requests
import logging
import re
import time
from typing import Optional, Dict, Any, List, Callable
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WavespeedClient:
    """Client for interacting with Wavespeed AI video generation API."""

    def __init__(self):
        """Initialize the Wavespeed AI client with API credentials."""
        logger.info("=" * 80)
        logger.info("Initializing WavespeedClient")
        logger.info("=" * 80)

        api_key = os.environ.get("WAVESPEED_API_KEY")
        if not api_key:
            logger.error("WAVESPEED_API_KEY environment variable is not set!")
            raise ValueError(
                "WAVESPEED_API_KEY environment variable is not set. "
                "Please set it with your Wavespeed API key."
            )

        # Log masked API key for verification (show first/last 4 chars)
        masked_key = f"{api_key[:4]}...{api_key[-4:]}" if len(api_key) > 8 else "****"
        logger.info(f"API Key found: {masked_key}")

        self.api_key = api_key
        self.base_url = "https://api.wavespeed.ai/api/v3/alibaba/wan-2.5/text-to-video"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        logger.info(f"Base URL: {self.base_url}")
        logger.info(f"Headers configured (Authorization header present: {bool(self.headers.get('Authorization'))})")
        logger.info("WavespeedClient initialized successfully")
        logger.info("=" * 80)

    def generate_video(
        self,
        prompt: str,
        duration_seconds: int = 5,
        fps: int = 24,
        dimension: str = "1280*720",
        seed: Optional[int] = None,
        images: Optional[List[str]] = None,
        max_retries: int = 3,
        retry_delay: int = 5,
        progress_callback: Optional[Callable[[str, Dict], None]] = None
    ) -> Dict[str, Any]:
        """
        Generate a video using Wavespeed AI (Alibaba Wan 2.5) from a text prompt.

        Args:
            prompt: Text description of the video to generate
            duration_seconds: Duration of the video in seconds (default: 5)
            fps: Frames per second (not used by Wavespeed API)
            dimension: Video dimensions as "WIDTH*HEIGHT" (default: "1280*720")
            seed: Random seed for reproducibility (default: -1)
            images: List of image sources/URLs (not currently supported by Wavespeed)
            max_retries: Maximum retry attempts for transient failures (default: 3)
            retry_delay: Delay in seconds between retries (default: 5)
            progress_callback: Optional callback function(status: str, data: dict) for progress updates

        Returns:
            Dict containing video generation response with video URL or data

        Raises:
            ValueError: If parameters are invalid
            Exception: If API call fails after retries
        """
        # Build the Wavespeed API request payload
        payload = {
            "duration": duration_seconds,
            "enable_prompt_expansion": False,
            "prompt": prompt,
            "seed": seed if seed is not None else -1,
            "size": dimension
        }

        logger.info("=" * 80)
        logger.info("WAVESPEED API REQUEST")
        logger.info("=" * 80)
        logger.info(f"URL: {self.base_url}")
        logger.info(f"Method: POST")
        logger.info(f"Timeout: 120 seconds")
        logger.info("Request Headers:")
        for key, value in self.headers.items():
            if key == "Authorization":
                # Mask the authorization header
                masked_value = f"Bearer {value[7:11]}...{value[-4:]}" if len(value) > 15 else "Bearer ****"
                logger.info(f"  {key}: {masked_value}")
            else:
                logger.info(f"  {key}: {value}")
        logger.info("Request Payload:")
        logger.info(json.dumps(payload, indent=2))
        logger.info("=" * 80)

        # Notify progress callback
        if progress_callback:
            progress_callback("api_request", {"payload": payload})

        last_exception = None
        for attempt in range(max_retries):
            try:
                # Make API call to Wavespeed AI
                if attempt > 0:
                    logger.info(f"Retry attempt {attempt + 1}/{max_retries}")
                logger.info("Sending POST request to Wavespeed API...")
                request_start = datetime.now()

                response = requests.post(
                    self.base_url,
                    headers=self.headers,
                    json=payload,
                    timeout=120  # 2 minute timeout for video generation
                )

                request_duration = (datetime.now() - request_start).total_seconds()
                logger.info(f"Request completed in {request_duration:.2f} seconds")

                # Log response status
                logger.info("=" * 80)
                logger.info("WAVESPEED API RESPONSE")
                logger.info("=" * 80)
                logger.info(f"Status Code: {response.status_code}")
                logger.info(f"Response Headers:")
                for key, value in response.headers.items():
                    logger.info(f"  {key}: {value}")

                # Check for HTTP errors
                response.raise_for_status()

                # Parse response
                result = response.json()

                # Log full response
                logger.info("Response Body:")
                logger.info(json.dumps(result, indent=2))
                logger.info("=" * 80)

                # Debug: Print raw response (keeping for backward compatibility)
                print(f"\n[DEBUG] API Response: {json.dumps(result, indent=2)}\n")

                # Check if response has nested data structure
                if "data" in result and isinstance(result["data"], dict):
                    data = result["data"]
                    logger.info("Response has nested 'data' structure")

                    # Check if this is an async task that needs polling
                    if "id" in data and "status" in data:
                        task_id = data["id"]
                        poll_url = data.get("urls", {}).get("get")
                        logger.info(f"Async task detected - Task ID: {task_id}")
                        logger.info(f"Initial status: {data.get('status')}")

                        # If we have a custom poll URL, use it
                        if poll_url:
                            logger.info(f"Using custom poll URL: {poll_url}")
                            return self._poll_for_completion(task_id, custom_poll_url=poll_url, progress_callback=progress_callback)
                        else:
                            logger.info("Using default poll URL pattern")
                            return self._poll_for_completion(task_id, progress_callback=progress_callback)

                # Fallback for non-nested responses
                elif "task_id" in result or "id" in result:
                    # Poll for completion
                    task_id = result.get("task_id") or result.get("id")
                    logger.info(f"Async task detected (non-nested) - Task ID: {task_id}")
                    return self._poll_for_completion(task_id, progress_callback=progress_callback)

                logger.info("Response appears to be synchronous (no task_id found)")
                return result

            except requests.exceptions.Timeout as e:
                last_exception = e
                logger.warning(f"Timeout on attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    logger.info(f"Waiting {retry_delay}s before retry...")
                    time.sleep(retry_delay)
                    continue
                # Last attempt - will raise below

            except requests.exceptions.ConnectionError as e:
                last_exception = e
                logger.warning(f"Connection error on attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    logger.info(f"Waiting {retry_delay}s before retry...")
                    time.sleep(retry_delay)
                    continue
                # Last attempt - will raise below

            except requests.exceptions.RequestException as e:
                # Don't retry on 4xx client errors
                if hasattr(e, 'response') and e.response and 400 <= e.response.status_code < 500:
                    logger.error("=" * 80)
                    logger.error("WAVESPEED API CLIENT ERROR (4xx) - NOT RETRYING")
                    logger.error("=" * 80)
                    logger.error(f"Status Code: {e.response.status_code}")
                    logger.error(f"Response Body: {e.response.text}")
                    logger.error("=" * 80)
                    raise Exception(f"Client error (HTTP {e.response.status_code}): {e.response.text}")

                # Retry on 5xx server errors
                last_exception = e
                logger.warning(f"Request error on attempt {attempt + 1}/{max_retries}: {str(e)}")
                if attempt < max_retries - 1:
                    logger.info(f"Waiting {retry_delay}s before retry...")
                    time.sleep(retry_delay)
                    continue
                # Last attempt - will raise below

        # All retries exhausted
        logger.error("=" * 80)
        logger.error("WAVESPEED API REQUEST FAILED AFTER ALL RETRIES")
        logger.error("=" * 80)
        logger.error(f"Error Type: {type(last_exception).__name__}")
        logger.error(f"Error Message: {str(last_exception)}")
        if hasattr(last_exception, 'response') and last_exception.response is not None:
            logger.error(f"Response Status Code: {last_exception.response.status_code}")
            logger.error(f"Response Body: {last_exception.response.text}")
        logger.error("=" * 80)
        raise Exception(f"Failed to generate video after {max_retries} attempts: {str(last_exception)}")

    def _poll_for_completion(self, task_id: str, max_wait_seconds: int = 300, custom_poll_url: Optional[str] = None, progress_callback: Optional[Callable[[str, Dict], None]] = None) -> Dict[str, Any]:
        """
        Poll the Wavespeed API for task completion.

        Args:
            task_id: The task ID to poll for
            max_wait_seconds: Maximum time to wait (default 5 minutes)
            custom_poll_url: Custom polling URL from API response (optional)
            progress_callback: Optional callback function for progress updates

        Returns:
            Dict containing the final result with video URL
        """

        poll_url = custom_poll_url or f"https://api.wavespeed.ai/api/v3/predictions/{task_id}/result"
        start_time = time.time()
        poll_interval = 5  # Poll every 5 seconds

        logger.info("=" * 80)
        logger.info("STARTING POLLING FOR VIDEO COMPLETION")
        logger.info("=" * 80)
        logger.info(f"Task ID: {task_id}")
        logger.info(f"Polling URL: {poll_url}")
        logger.info(f"Max wait time: {max_wait_seconds} seconds")
        logger.info(f"Poll interval: {poll_interval} seconds")
        logger.info("=" * 80)

        print(f"Video generation started. Task ID: {task_id}")
        print(f"Polling URL: {poll_url}")
        print("Waiting for video to be ready...")

        poll_count = 0
        while time.time() - start_time < max_wait_seconds:
            try:
                poll_count += 1
                elapsed = int(time.time() - start_time)

                logger.info(f"--- Poll #{poll_count} (elapsed: {elapsed}s) ---")
                logger.info(f"Sending GET request to: {poll_url}")

                response = requests.get(poll_url, headers=self.headers)

                logger.info(f"Poll response status code: {response.status_code}")
                response.raise_for_status()

                result = response.json()

                # Log full polling response
                logger.info("Poll response body:")
                logger.info(json.dumps(result, indent=2))

                # Debug: Print polling response (keeping for backward compatibility)
                print(f"[DEBUG] Poll Response: {json.dumps(result, indent=2)}")

                # Handle nested response structure
                if "data" in result and isinstance(result["data"], dict):
                    data = result["data"]
                    status = data.get("status", "").lower()
                    logger.info(f"Response structure: nested (data.status = {status})")
                else:
                    status = result.get("status", "").lower()
                    data = result
                    logger.info(f"Response structure: flat (status = {status})")

                if status == "completed" or status == "success" or status == "succeeded":
                    logger.info("=" * 80)
                    logger.info("VIDEO GENERATION COMPLETED SUCCESSFULLY!")
                    logger.info("=" * 80)
                    logger.info(f"Total polls: {poll_count}")
                    logger.info(f"Total time: {elapsed} seconds")

                    # Log video URL if available
                    video_url = None
                    if "outputs" in data:
                        video_url = data["outputs"][0] if isinstance(data["outputs"], list) else data["outputs"]
                    elif "url" in data:
                        video_url = data["url"]
                    elif "video_url" in data:
                        video_url = data["video_url"]

                    if video_url:
                        logger.info(f"Video URL: {video_url}")
                    logger.info("=" * 80)

                    print("Video generation completed!")
                    # Return the data object if nested, otherwise the full result
                    return data if "data" in result else result

                elif status == "failed" or status == "error":
                    error_msg = data.get("error") or result.get("error") or "Unknown error"
                    logger.error("=" * 80)
                    logger.error("VIDEO GENERATION FAILED")
                    logger.error("=" * 80)
                    logger.error(f"Status: {status}")
                    logger.error(f"Error message: {error_msg}")
                    logger.error(f"Total polls: {poll_count}")
                    logger.error(f"Total time: {elapsed} seconds")
                    logger.error("=" * 80)
                    raise Exception(f"Video generation failed: {error_msg}")

                else:
                    # Still processing
                    logger.info(f"Status: {status} - Still processing...")
                    logger.info(f"Waiting {poll_interval} seconds before next poll...")
                    print(f"Still processing... ({elapsed}s elapsed, status: {status})")

                    # Send progress update
                    if progress_callback:
                        progress_callback("polling", {
                            "poll_count": poll_count,
                            "elapsed_seconds": elapsed,
                            "status": status,
                            "task_id": task_id
                        })

                    time.sleep(poll_interval)

            except requests.exceptions.RequestException as e:
                logger.error("=" * 80)
                logger.error("POLLING REQUEST FAILED")
                logger.error("=" * 80)
                logger.error(f"Error Type: {type(e).__name__}")
                logger.error(f"Error Message: {str(e)}")
                logger.error(f"Poll count: {poll_count}")
                logger.error(f"Elapsed time: {elapsed} seconds")
                if hasattr(e, 'response') and e.response is not None:
                    logger.error(f"Response Status Code: {e.response.status_code}")
                    logger.error(f"Response Body: {e.response.text}")
                logger.error("=" * 80)
                raise Exception(f"Failed to poll task status: {str(e)}")

        logger.error("=" * 80)
        logger.error("VIDEO GENERATION TIMED OUT")
        logger.error("=" * 80)
        logger.error(f"Max wait time reached: {max_wait_seconds} seconds")
        logger.error(f"Total polls: {poll_count}")
        logger.error("=" * 80)
        raise Exception(f"Video generation timed out after {max_wait_seconds} seconds")

    def download_video(self, video_url: str, output_path: str) -> str:
        """
        Download a video from the given URL.

        Args:
            video_url: URL of the video to download
            output_path: Local path to save the video

        Returns:
            Path to the downloaded video file
        """
        logger.info("=" * 80)
        logger.info("DOWNLOADING VIDEO")
        logger.info("=" * 80)
        logger.info(f"Video URL: {video_url}")
        logger.info(f"Output path: {output_path}")

        try:
            print(f"Downloading video to {output_path}...")
            logger.info("Sending GET request to download video...")

            download_start = datetime.now()
            response = requests.get(video_url, stream=True, timeout=60)

            logger.info(f"Download response status code: {response.status_code}")
            response.raise_for_status()

            # Get content length if available
            content_length = response.headers.get('content-length')
            if content_length:
                logger.info(f"Content length: {int(content_length) / 1024 / 1024:.2f} MB")

            bytes_downloaded = 0
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    bytes_downloaded += len(chunk)

            download_duration = (datetime.now() - download_start).total_seconds()

            logger.info(f"Downloaded {bytes_downloaded / 1024 / 1024:.2f} MB in {download_duration:.2f} seconds")
            logger.info(f"Download speed: {bytes_downloaded / 1024 / 1024 / download_duration:.2f} MB/s")
            logger.info(f"✓ Video downloaded successfully to {output_path}")
            logger.info("=" * 80)

            print(f"✓ Video downloaded successfully to {output_path}")
            return output_path

        except requests.exceptions.RequestException as e:
            logger.error("=" * 80)
            logger.error("VIDEO DOWNLOAD FAILED")
            logger.error("=" * 80)
            logger.error(f"Error Type: {type(e).__name__}")
            logger.error(f"Error Message: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"Response Status Code: {e.response.status_code}")
            logger.error("=" * 80)
            raise Exception(f"Failed to download video: {str(e)}")


# Tool functions for Bedrock Agent integration

def generate_video_from_prompt(
    prompt: str,
    duration: int = 5,
    fps: int = 24,
    resolution: str = "1280*720",
    seed: Optional[int] = None,
    download: bool = False,
    output_dir: str = "./generated_videos",
    progress_callback: Optional[Callable[[str, Dict], None]] = None
) -> Dict[str, Any]:
    """
    Generate a video from a text prompt using Wavespeed AI (Alibaba Wan 2.5).

    This tool is designed to be used by Bedrock Agents to generate actual
    video content from the detailed video prompts created by the Video Prompt
    Generator Agent.

    Args:
        prompt: Detailed text description of the video to generate
        duration: Video duration in seconds (5 is default)
        fps: Frames per second (not used by Wavespeed API)
        resolution: Video resolution in "WIDTH*HEIGHT" format (e.g., "1280*720", "1920*1080")
        seed: Optional random seed for reproducibility (-1 for random)
        download: If True, download the video to local disk
        output_dir: Directory to save downloaded videos
        progress_callback: Optional callback function(status: str, data: dict) for real-time updates

    Returns:
        Dict with keys:
            - success: bool
            - video_url: str (if successful)
            - video_id: str (if successful)
            - local_path: str (if download=True and successful)
            - error: str (if failed)
            - error_code: str (if failed)
            - metadata: dict with generation parameters
    """
    logger.info("\n" + "=" * 80)
    logger.info("TOOL CALLED: generate_video_from_prompt")
    logger.info("=" * 80)
    logger.info(f"Prompt: {prompt[:100]}..." if len(prompt) > 100 else f"Prompt: {prompt}")
    logger.info(f"Duration: {duration} seconds")
    logger.info(f"FPS: {fps}")
    logger.info(f"Resolution: {resolution}")
    logger.info(f"Seed: {seed}")
    logger.info(f"Download: {download}")
    logger.info(f"Output dir: {output_dir}")
    logger.info("=" * 80)

    print(f"\n[DEBUG] Starting generate_video_from_prompt()")
    print(f"[DEBUG] Parameters: duration={duration}, resolution={resolution}, download={download}")

    # PRE-FLIGHT VALIDATION
    logger.info("Running pre-flight validation...")

    # 1. Check API key
    if not os.environ.get("WAVESPEED_API_KEY"):
        logger.error("WAVESPEED_API_KEY not set!")
        return {
            "success": False,
            "error": "WAVESPEED_API_KEY environment variable not set",
            "error_code": "MISSING_API_KEY",
            "metadata": {
                "duration": duration,
                "fps": fps,
                "resolution": resolution
            }
        }

    # 2. Validate prompt
    if not prompt or len(prompt.strip()) < 10:
        logger.error(f"Invalid prompt: too short (length={len(prompt.strip())})")
        return {
            "success": False,
            "error": "Prompt must be at least 10 characters long",
            "error_code": "INVALID_PROMPT",
            "metadata": {
                "prompt_length": len(prompt.strip()) if prompt else 0,
                "duration": duration,
                "fps": fps,
                "resolution": resolution
            }
        }

    # 3. Validate resolution format
    if not re.match(r'^\d+\*\d+$', resolution):
        logger.error(f"Invalid resolution format: {resolution}")
        return {
            "success": False,
            "error": f"Invalid resolution format: '{resolution}'. Must use 'WIDTH*HEIGHT' format (e.g., '1280*720')",
            "error_code": "INVALID_RESOLUTION",
            "metadata": {
                "resolution_provided": resolution,
                "duration": duration,
                "fps": fps
            }
        }

    logger.info("✓ Pre-flight validation passed")

    # Notify progress callback
    if progress_callback:
        progress_callback("initializing", {"prompt_length": len(prompt)})

    try:
        logger.info("Creating WavespeedClient instance...")
        client = WavespeedClient()
        print(f"[DEBUG] WavespeedClient initialized successfully")

        logger.info("Calling client.generate_video()...")
        print(f"[DEBUG] Calling client.generate_video()...")
        result = client.generate_video(
            prompt=prompt,
            duration_seconds=duration,
            fps=fps,
            dimension=resolution,
            seed=seed,
            progress_callback=progress_callback
        )
        logger.info("client.generate_video() returned successfully")
        logger.info(f"Result keys: {list(result.keys())}")
        print(f"[DEBUG] client.generate_video() returned")
        print(f"[DEBUG] Result keys: {list(result.keys())}")

        # Extract video URL from various possible response formats
        video_url = None
        video_id = None

        # Try to get video ID
        for id_field in ["video_id", "videoId", "id", "task_id", "taskId"]:
            if id_field in result:
                video_id = result[id_field]
                break

        # Check if video is in outputs array (Wavespeed format)
        if "outputs" in result and isinstance(result["outputs"], list) and len(result["outputs"]) > 0:
            # Get the first output (usually the video)
            first_output = result["outputs"][0]
            if isinstance(first_output, str):
                video_url = first_output
            elif isinstance(first_output, dict):
                # Try common field names in the output object
                for url_field in ["url", "video_url", "videoUrl", "output_url"]:
                    if url_field in first_output:
                        video_url = first_output[url_field]
                        break

        # If not in outputs, try top-level fields
        if not video_url:
            for url_field in ["video_url", "videoUrl", "url", "output_url", "video"]:
                if url_field in result:
                    video_url = result[url_field]
                    break

        # If still not found, check nested structures
        if not video_url:
            for nested_field in ["result", "output", "data"]:
                if nested_field in result and isinstance(result[nested_field], dict):
                    for url_field in ["video_url", "videoUrl", "url", "output_url", "video"]:
                        if url_field in result[nested_field]:
                            video_url = result[nested_field][url_field]
                            break
                    if video_url:
                        break

        logger.info(f"Extracted video_url: {video_url}")
        logger.info(f"Extracted video_id: {video_id}")
        print(f"[DEBUG] Extracted video_url: {video_url}")
        print(f"[DEBUG] Extracted video_id: {video_id}")

        response_data = {
            "success": True,
            "video_url": video_url,
            "video_id": video_id,
            "metadata": {
                "duration": duration,
                "fps": fps,
                "resolution": resolution,
                "seed": seed,
                "prompt_length": len(prompt)
            }
        }

        # Download video if requested
        if download and video_url:
            logger.info("Download requested and video_url available")
            print(f"[DEBUG] Download requested and video_url available")

            # Notify progress callback
            if progress_callback:
                progress_callback("downloading", {"video_url": video_url})

            # CRITICAL FIX: Removed duplicate "import os" - os is already imported at top of file (line 8)
            # The duplicate import was causing UnboundLocalError when checking os.environ earlier in function
            os.makedirs(output_dir, exist_ok=True)

            # Generate filename
            timestamp = __import__('datetime').datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"video_{timestamp}_{video_id or 'generated'}.mp4"
            output_path = os.path.join(output_dir, filename)

            logger.info(f"Downloading to: {output_path}")
            print(f"[DEBUG] Downloading to: {output_path}")
            # Download
            local_path = client.download_video(video_url, output_path)
            response_data["local_path"] = local_path

            # Notify completion
            if progress_callback:
                progress_callback("completed", {"local_path": local_path})
        elif download and not video_url:
            logger.warning("Download requested but no video_url found!")
            print(f"[DEBUG] Download requested but no video_url found!")
        else:
            logger.info(f"Download not requested (download={download})")
            print(f"[DEBUG] Download not requested (download={download})")

        logger.info("=" * 80)
        logger.info("TOOL COMPLETED SUCCESSFULLY: generate_video_from_prompt")
        logger.info(f"Success: {response_data['success']}")
        logger.info(f"Video URL: {response_data['video_url']}")
        logger.info(f"Video ID: {response_data['video_id']}")
        logger.info("=" * 80)

        print(f"[DEBUG] Returning response_data")
        return response_data

    except Exception as e:
        logger.error("=" * 80)
        logger.error("TOOL FAILED: generate_video_from_prompt")
        logger.error("=" * 80)
        logger.error(f"Exception Type: {type(e).__name__}")
        logger.error(f"Exception Message: {str(e)}")
        logger.error("=" * 80)

        print(f"[DEBUG] Exception caught in generate_video_from_prompt: {str(e)}")
        import traceback
        traceback.print_exc()

        # Determine error code based on exception
        error_code = "UNKNOWN_ERROR"
        error_msg = str(e)

        if "timed out" in error_msg.lower() or "timeout" in error_msg.lower():
            error_code = "TIMEOUT"
        elif "failed after" in error_msg.lower() and "attempts" in error_msg.lower():
            error_code = "RETRY_EXHAUSTED"
        elif "client error" in error_msg.lower() or "http 4" in error_msg.lower():
            error_code = "API_CLIENT_ERROR"
        elif "api" in error_msg.lower() or "wavespeed" in error_msg.lower():
            error_code = "API_ERROR"

        return {
            "success": False,
            "error": error_msg,
            "error_code": error_code,
            "metadata": {
                "duration": duration,
                "fps": fps,
                "resolution": resolution
            }
        }


def batch_generate_videos(
    prompts: List[Dict[str, Any]],
    default_duration: int = 5,
    default_fps: int = 24,
    default_resolution: str = "1280*720"
) -> List[Dict[str, Any]]:
    """
    Generate multiple videos from a batch of prompts.

    Args:
        prompts: List of prompt dictionaries, each containing:
            - prompt: str (required)
            - duration: int (optional)
            - fps: int (optional)
            - resolution: str (optional)
            - seed: int (optional)
        default_duration: Default duration if not specified
        default_fps: Default FPS if not specified
        default_resolution: Default resolution if not specified

    Returns:
        List of generation results
    """
    logger.info("\n" + "=" * 80)
    logger.info("TOOL CALLED: batch_generate_videos")
    logger.info("=" * 80)
    logger.info(f"Number of prompts: {len(prompts)}")
    logger.info(f"Default duration: {default_duration}s")
    logger.info(f"Default FPS: {default_fps}")
    logger.info(f"Default resolution: {default_resolution}")
    logger.info("=" * 80)

    results = []

    for i, prompt_config in enumerate(prompts, 1):
        logger.info(f"\n--- Processing prompt {i}/{len(prompts)} ---")
        logger.info(f"Prompt ID: {prompt_config.get('id', f'prompt_{len(results)}')}")

        result = generate_video_from_prompt(
            prompt=prompt_config["prompt"],
            duration=prompt_config.get("duration", default_duration),
            fps=prompt_config.get("fps", default_fps),
            resolution=prompt_config.get("resolution", default_resolution),
            seed=prompt_config.get("seed")
        )

        result["prompt_id"] = prompt_config.get("id", f"prompt_{len(results)}")
        results.append(result)

        logger.info(f"Result for prompt {i}: {'SUCCESS' if result['success'] else 'FAILED'}")

    logger.info("\n" + "=" * 80)
    logger.info("TOOL COMPLETED: batch_generate_videos")
    logger.info("=" * 80)
    successful = sum(1 for r in results if r.get('success'))
    logger.info(f"Total prompts: {len(results)}")
    logger.info(f"Successful: {successful}")
    logger.info(f"Failed: {len(results) - successful}")
    logger.info("=" * 80)

    return results


def generate_video_with_image(
    prompt: str,
    image_url: str,
    duration: int = 5,
    fps: int = 24,
    resolution: str = "1280*720"
) -> Dict[str, Any]:
    """
    Generate a video from a text prompt and a starting image.

    Note: Image support may not be available in Wavespeed AI.
    This function is kept for compatibility but may return an error.

    Args:
        prompt: Text description of the video
        image_url: URL or path to the image to use as reference
        duration: Video duration in seconds
        fps: Frames per second
        resolution: Video resolution

    Returns:
        Generation result dictionary
    """
    logger.info("\n" + "=" * 80)
    logger.info("TOOL CALLED: generate_video_with_image")
    logger.info("=" * 80)
    logger.info(f"Prompt: {prompt[:100]}..." if len(prompt) > 100 else f"Prompt: {prompt}")
    logger.info(f"Image URL: {image_url}")
    logger.info(f"Duration: {duration}s")
    logger.info(f"FPS: {fps}")
    logger.info(f"Resolution: {resolution}")
    logger.info("=" * 80)

    try:
        logger.info("Creating WavespeedClient instance...")
        client = WavespeedClient()

        logger.info("Calling client.generate_video() with image...")
        result = client.generate_video(
            prompt=prompt,
            duration_seconds=duration,
            fps=fps,
            dimension=resolution,
            images=[{"url": image_url}]
        )

        video_url = result.get("videoUrl", result.get("video_url", result.get("url")))
        video_id = result.get("videoId", result.get("video_id", result.get("id")))

        logger.info("=" * 80)
        logger.info("TOOL COMPLETED SUCCESSFULLY: generate_video_with_image")
        logger.info(f"Video URL: {video_url}")
        logger.info(f"Video ID: {video_id}")
        logger.info("=" * 80)

        return {
            "success": True,
            "video_url": video_url,
            "video_id": video_id,
            "metadata": {
                "duration": duration,
                "fps": fps,
                "resolution": resolution,
                "used_image": image_url
            }
        }

    except Exception as e:
        logger.error("=" * 80)
        logger.error("TOOL FAILED: generate_video_with_image")
        logger.error("=" * 80)
        logger.error(f"Exception Type: {type(e).__name__}")
        logger.error(f"Exception Message: {str(e)}")
        logger.error("=" * 80)

        return {
            "success": False,
            "error": str(e)
        }
