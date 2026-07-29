"""
stt/contracts.py — Speech-to-Text Schemas and Contracts.
Marked: [PLANNED / NOT IMPLEMENTED]
"""

from pydantic import BaseModel, Field
from typing import Optional, List


class STTTranscribeRequest(BaseModel):
    """
    Request schema for future Speech-to-Text transcription.
    [PLANNED / NOT IMPLEMENTED]
    """
    audio_base64: Optional[str] = Field(None, description="Base64 encoded audio content")
    language: Optional[str] = Field(default="en", description="Target ISO language code or auto-detect")
    model_size: str = Field(default="whisper-tiny", description="Whisper model variant (tiny, base, small, medium)")


class STTTranscribeResponse(BaseModel):
    """
    Response schema for Speech-to-Text transcription.
    [PLANNED / NOT IMPLEMENTED]
    """
    text: str = Field(..., description="Transcribed text output")
    language_detected: str = Field(..., description="Detected audio language")
    confidence: float = Field(..., description="Transcription confidence score (0.0 - 1.0)")
    status: str = Field(default="PLANNED_NOT_IMPLEMENTED")
