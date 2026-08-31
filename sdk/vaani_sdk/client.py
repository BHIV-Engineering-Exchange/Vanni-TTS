"""
sdk/vaani_sdk/client.py — Canonical Python SDK for the Vaani Voice Platform.
"""

import asyncio
import httpx
import logging
import time
from typing import Dict, Any, List, Optional

logger = logging.getLogger("VaaniSDK")


class VaaniError(Exception):
    """Base exception for Vaani SDK."""
    pass


class VaaniConnectionError(VaaniError):
    """Raised when the Vaani platform is unreachable."""
    pass


class VaaniTimeoutError(VaaniError):
    """Raised when the Vaani platform request times out."""
    pass


class VaaniAsyncClient:
    """
    Asynchronous client for interacting with the Vaani V1 Voice Platform.
    Includes connection pooling, timeouts, and automatic retry with linear/exponential backoff.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8016",
        api_key: Optional[str] = None,
        timeout: float = 20.0,
        max_retries: int = 3
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        
        # Build headers
        self.headers = {}
        if self.api_key:
            self.headers["Authorization"] = f"Bearer {self.api_key}"

    async def _request(
        self,
        method: str,
        path: str,
        json: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
        stream: bool = False
    ) -> httpx.Response:
        """Helper to execute requests with retry logic."""
        url = f"{self.base_url}{path}"
        
        last_error = None
        for attempt in range(1, self.max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout, headers=self.headers) as client:
                    if method.upper() == "POST":
                        response = await client.post(url, json=json, params=params)
                    else:
                        response = await client.get(url, params=params)
                    
                    if response.status_code == 401:
                        raise VaaniError("Authentication failed: Invalid API key")
                    
                    if response.status_code == 503:
                        # Engine initializing or GPU down
                        raise VaaniConnectionError(f"Vaani Service Temporarily Unavailable (503): {response.text}")
                    
                    response.raise_for_status()
                    return response
                    
            except httpx.TimeoutException as e:
                last_error = VaaniTimeoutError(f"Request timed out (attempt {attempt}/{self.max_retries}): {e}")
            except httpx.RequestError as e:
                last_error = VaaniConnectionError(f"Connection error (attempt {attempt}/{self.max_retries}): {e}")
            except Exception as e:
                if not isinstance(e, VaaniError):
                    last_error = VaaniError(f"Unexpected error: {e}")
                else:
                    raise e
            
            if attempt < self.max_retries:
                # Linear backoff: 1s, 2s, 3s...
                sleep_time = attempt * 1.0
                logger.warning(f"Retrying request in {sleep_time}s due to: {last_error}")
                await asyncio.sleep(sleep_time)
        
        raise last_error or VaaniError("Request failed after max retries")

    async def check_health(self) -> Dict[str, Any]:
        """Check the status and health of the Vaani engine."""
        try:
            response = await self._request("GET", "/health")
            return response.json()
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {"status": "unhealthy", "error": str(e)}

    async def is_ready(self) -> bool:
        """Return True if the engine is healthy and the model is fully loaded."""
        health = await self.check_health()
        return health.get("status") == "healthy" and health.get("model_loaded", False)

    async def synthesize(
        self,
        text: str,
        language: str = "en",
        voice_profile: str = "vaani_teacher"
    ) -> bytes:
        """
        Synthesize text to speech.
        Returns the raw WAV audio bytes.
        """
        payload = {
            "text": text,
            "language": language,
            "voice_profile": voice_profile
        }
        
        response = await self._request("POST", "/v1/tts/synthesize", json=payload)
        return response.content

    async def get_voices(self) -> List[Dict[str, Any]]:
        """List available voices on the platform."""
        response = await self._request("GET", "/v1/tts/voices")
        data = response.json()
        return data.get("voices", [])

    async def get_languages(self) -> List[str]:
        """List supported languages on the platform."""
        response = await self._request("GET", "/v1/tts/languages")
        data = response.json()
        return data.get("languages", [])


class VaaniClient:
    """
    Synchronous client wrapper for the Vaani Voice Platform.
    Useful for simple script execution or synchronous consumers.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8016",
        api_key: Optional[str] = None,
        timeout: float = 20.0,
        max_retries: int = 3
    ):
        self._async_client = VaaniAsyncClient(
            base_url=base_url,
            api_key=api_key,
            timeout=timeout,
            max_retries=max_retries
        )
        self._loop = asyncio.get_event_loop()

    def _run(self, coro):
        if self._loop.is_running():
            # If already running in a thread with a loop, use a new event loop
            return asyncio.run(coro)
        return self._loop.run_until_complete(coro)

    def check_health(self) -> Dict[str, Any]:
        return self._run(self._async_client.check_health())

    def is_ready(self) -> bool:
        return self._run(self._async_client.is_ready())

    def synthesize(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> bytes:
        return self._run(self._async_client.synthesize(text, language, voice_profile))

    def get_voices(self) -> List[Dict[str, Any]]:
        return self._run(self._async_client.get_voices())

    def get_languages(self) -> List[str]:
        return self._run(self._async_client.get_languages())
