# Phase 7 — Canonical Voice Platform Contracts (V1 Frozen)

This document freezes all REST API endpoints, SDK client signatures, and metadata schemas for **Vaani V1**.

---

## 1. REST API Schemas

### 1.1 `POST /v1/tts/synthesize`
- **Request Body**:
  ```json
  {
    "text": "String (1 to 5000 chars, required)",
    "language": "ISO 639-1 code ('en', 'hi', 'ar', 'es', 'fr', 'ja'), default: 'en'",
    "voice_profile": "String ('vaani_teacher'), default: 'vaani_teacher'"
  }
  ```
- **Response**: `audio/wav` binary byte stream with response headers:
  - `Content-Type`: `audio/wav`
  - `X-TTS-Engine`: `"cache" | "xtts_v2" | "kokoro_onnx" | "pyttsx3"`
  - `X-TTS-Duration-Seconds`: `"0.145"`

### 1.2 `GET /v1/tts/voices`
- **Response Payload**:
  ```json
  {
    "voices": [
      {
        "name": "Vaani Teacher",
        "id": "vaani_teacher",
        "languages": ["en", "hi", "ar", "es", "fr", "ja"],
        "gender": "Female",
        "age": "Adult"
      }
    ],
    "total": 1
  }
  ```

### 1.3 `GET /health`
- **Response Payload**:
  ```json
  {
    "status": "healthy",
    "device": "cuda" | "cpu",
    "device_name": "NVIDIA GeForce GTX ...",
    "model_loaded": true,
    "engines": {
      "xtts_v2": boolean,
      "kokoro_onnx": boolean,
      "pyttsx3": true
    }
  }
  ```

### 1.4 `POST /v1/stt/transcribe` (Phase 8 Stub)
- **Status Code**: `501 Not Implemented`
- **Response Payload**:
  ```json
  {
    "detail": "Speech-to-Text transcription endpoint is drafted but not implemented yet in Vaani V1."
  }
  ```

---

## 2. SDK Contract (`vaani_sdk`)

### `VaaniClient` Signature
```python
class VaaniClient:
    def __init__(self, base_url: str = "http://localhost:8008", api_key: Optional[str] = None, timeout: float = 20.0, max_retries: int = 3): ...
    def check_health(self) -> Dict[str, Any]: ...
    def is_ready(self) -> bool: ...
    def synthesize(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> bytes: ...
    def get_voices(self) -> List[Dict[str, Any]]: ...
    def get_languages(self) -> List[str]: ...
```

---

## 3. Backward Compatibility & Versioning Strategy
- Minor contract additions retain strict backward compatibility under `/v1/`.
- Future Speech-to-Text extensions will use `/v1/stt/` endpoints without breaking `/v1/tts/`.
