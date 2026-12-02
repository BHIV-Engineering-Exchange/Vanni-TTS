"""
sentinel/main.py — FastAPI Application Gateway for Vaani V1 Platform.
"""

import os
import sys
import time
import asyncio
import logging
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Header, Response, Depends, status
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

# Ensure sibling packages can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tts.engine import get_engine, generate_voice, UNSUPPORTED_LANGUAGE_PREFIX, NO_ENGINE_PREFIX, PYTTSX3_AVAILABLE
from sentinel.cache import VaaniCache

# Initialize persistent cache
cache = VaaniCache()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VaaniSentinel")

app = FastAPI(
    title="Vaani Sovereign Voice Platform API",
    description="Unified API gateway for sovereign speech synthesis and telemetry",
    version="1.0.0"
)

# ──────────────────────────────────────────────────────────────
# Authentication Configuration
# ──────────────────────────────────────────────────────────────
VAANI_API_KEY = os.getenv("VAANI_API_KEY")

async def verify_api_key(authorization: Optional[str] = Header(None)):
    """API Key verification dependency."""
    if not VAANI_API_KEY:
        # If API key is not set in the environment, allow anonymous requests (for testing/development)
        return
        
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization Header"
        )
        
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Authorization Header Format. Use 'Bearer <token>'"
        )
        
    token = parts[1]
    if token != VAANI_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key"
        )

# ──────────────────────────────────────────────────────────────
# Pydantic Schemas
# ──────────────────────────────────────────────────────────────
class TTSRequest(BaseModel):
    text: str = Field(..., description="Text to synthesize", min_length=1)
    language: str = Field(default="en", description="ISO-639-1 language code")
    voice_profile: str = Field(default="vaani_teacher", description="Voice profile ID")

class VoiceDetail(BaseModel):
    name: str
    id: str
    languages: List[str]
    gender: str
    age: str

class VoicesResponse(BaseModel):
    voices: List[VoiceDetail]
    total: int

class LanguagesResponse(BaseModel):
    languages: List[str]

# ──────────────────────────────────────────────────────────────
# Health & Monitoring Endpoints
# ──────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    """
    Returns system status, device allocation, and model initialization state.
    """
    import torch
    
    engine = get_engine()
    xtts_loaded = engine.xtts_model is not None
    kokoro_loaded = engine.kokoro is not None
    available_languages = engine.get_available_languages()
    pyttsx3_operational = bool(PYTTSX3_AVAILABLE and available_languages)
    operational = xtts_loaded or kokoro_loaded or pyttsx3_operational

    device_name = "cpu"
    if torch.cuda.is_available():
        device_name = torch.cuda.get_device_name(0)

    return {
        "status": "healthy" if operational else "degraded",
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "device_name": device_name,
        "model_loaded": xtts_loaded or kokoro_loaded,
        "operational": operational,
        "available_languages": available_languages,
        "engines": {
            "xtts_v2": xtts_loaded,
            "kokoro_onnx": kokoro_loaded,
            "pyttsx3": PYTTSX3_AVAILABLE
        }
    }

# ──────────────────────────────────────────────────────────────
# Synthesis Endpoints
# ──────────────────────────────────────────────────────────────
@app.post(
    "/v1/tts/synthesize",
    response_class=Response,
    dependencies=[Depends(verify_api_key)]
)
async def tts_synthesize(request: TTSRequest):
    """
    Convert text to WAV audio bytes using the tiered offline engine.
    """
    # Safety character boundary check
    if len(request.text) > 5000:
        raise HTTPException(
            status_code=400,
            detail="Text length exceeds 5000 character maximum limit."
        )
        
    logger.info(f"Synthesizing text: {request.text[:40]}... (Len: {len(request.text)}) | Lang: {request.language}")
    
    # 1. Lookup in persistent SQLite cache
    cached_exists, output_path = cache.lookup(
        text=request.text,
        language=request.language,
        voice_profile=request.voice_profile
    )
    
    duration = 0.0
    engine_used = "cache"
    
    if cached_exists:
        logger.info(f"[CACHE HIT] Returning cached audio from disk: {output_path}")
    else:
        # 2. Cache miss — invoke tiered offline engine in worker thread
        start_time = time.time()
        output_path, error = await asyncio.to_thread(
            generate_voice,
            text=request.text,
            language=request.language,
            voice_profile=request.voice_profile
        )
        duration = time.time() - start_time
        
        if error or not output_path:
            logger.error(f"TTS Synthesis failed: {error}")
            if error and error.startswith(NO_ENGINE_PREFIX):
                raise HTTPException(
                    status_code=503,
                    detail=error
                )
            if error and error.startswith(UNSUPPORTED_LANGUAGE_PREFIX):
                raise HTTPException(
                    status_code=422,
                    detail=error
                )
            raise HTTPException(
                status_code=500,
                detail=f"Synthesis failed: {error}"
            )
            
        # 3. Store in persistent SQLite cache
        cache.insert(
            text=request.text,
            language=request.language,
            voice_profile=request.voice_profile,
            filepath=output_path
        )
        
        # Determine X-TTS-Engine header based on output filename
        filename = os.path.basename(output_path)
        engine_used = "pyttsx3"
        if filename.startswith("xtts"):
            engine_used = "xtts_v2"
        elif filename.startswith("kokoro"):
            engine_used = "kokoro_onnx"
        
    try:
        with open(output_path, "rb") as f:
            audio_bytes = f.read()
            
        if duration > 0:
            logger.info(f"Synthesized successfully in {duration:.2f}s. Size: {len(audio_bytes)} bytes.")
        else:
            logger.info(f"Served from cache successfully. Size: {len(audio_bytes)} bytes.")
            
        filename = os.path.basename(output_path)
            
        return Response(
            content=audio_bytes,
            media_type="audio/wav",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "X-TTS-Engine": engine_used,
                "X-TTS-Duration-Seconds": f"{duration:.3f}"
            }
        )
    except Exception as e:
        logger.error(f"Failed to read generated voice output: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to read audio output file: {e}"
        )

# ──────────────────────────────────────────────────────────────
# Catalogue Endpoints
# ──────────────────────────────────────────────────────────────
@app.get(
    "/v1/tts/voices",
    response_model=VoicesResponse,
    dependencies=[Depends(verify_api_key)]
)
async def get_voices():
    """
    Lists available offline speech voices.
    """
    voices_catalog = [
        {
            "name": "Vaani Teacher",
            "id": "vaani_teacher",
            "languages": ["en", "hi", "ar", "es", "fr", "ja"],
            "gender": "Female",
            "age": "Adult"
        }
    ]
    return VoicesResponse(voices=voices_catalog, total=len(voices_catalog))

@app.get(
    "/v1/tts/languages",
    response_model=LanguagesResponse,
    dependencies=[Depends(verify_api_key)]
)
async def get_languages():
    """
    Lists supported languages based on currently available providers.
    """
    available_langs = get_engine().get_available_languages()
    return LanguagesResponse(languages=available_langs)

# ──────────────────────────────────────────────────────────────
# Speech-To-Text Placeholder Endpoint (Future-ready)
# ──────────────────────────────────────────────────────────────
@app.post(
    "/v1/stt/transcribe",
    status_code=status.HTTP_501_NOT_IMPLEMENTED,
    dependencies=[Depends(verify_api_key)]
)
async def stt_transcribe():
    """
    Placeholder endpoint for future STT integration.
    Currently returns 501 Not Implemented.
    """
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={"detail": "Speech-to-Text transcription endpoint is drafted but not implemented yet in Vaani V1."}
    )

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8016"))
    uvicorn.run(app, host=host, port=port)


