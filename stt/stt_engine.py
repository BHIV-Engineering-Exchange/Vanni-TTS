"""
stt/stt_engine.py — Sovereign Speech-to-Text Engine Abstraction.
Marked: [PLANNED / NOT IMPLEMENTED]
"""

import logging
from typing import Tuple, Optional
from stt.contracts import STTTranscribeRequest, STTTranscribeResponse

logger = logging.getLogger("VaaniSTTEngine")


class VaaniSTTEngine:
    """
    STT Engine abstraction designed for local Whisper integration.
    Currently acts as a contract stub for Vaani V1.
    [PLANNED / NOT IMPLEMENTED]
    """

    def __init__(self, model_size: str = "whisper-tiny"):
        self.model_size = model_size
        self.model = None
        logger.info(f"Initialized STT Stub engine with model target: {self.model_size} [PLANNED / NOT IMPLEMENTED]")

    def transcribe(self, request: STTTranscribeRequest) -> STTTranscribeResponse:
        """
        Transcribe audio payload.
        Returns 501 / Not Implemented status schema in V1.
        """
        raise NotImplementedError(
            "Speech-To-Text (Whisper integration) is planned for Vaani V2 and not yet active in V1."
        )
