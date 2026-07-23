# Day 5 — Canonical Contracts: Vaani Sovereign Platform v1

This document specifies the versioned, canonical interfaces and schemas for **Vaani Sovereign Platform v1**. All client SDKs, gateway servers, and caching layers must conform to these definitions.

---

## 1. Voice Service API Contract (REST v1)

All endpoints are hosted on port `8008` (configurable). Request headers must contain `Authorization: Bearer <VAANI_API_KEY>` when authentication is enabled.

### 1.1. Synthesize Speech
*   **Method**: `POST`
*   **Path**: `/v1/tts/synthesize`
*   **Request Payload (JSON)**:
    ```json
    {
      "text": "Hello, this is a sovereign text-to-speech synthesize test.",
      "language": "en",
      "voice_profile": "vaani_teacher"
    }
    ```
*   **Request Constraints**:
    *   `text`: String, mandatory, 1 to 5000 characters. Cannot be empty or whitespace-only.
    *   `language`: ISO 639-1 language code (Supported: `en`, `hi`, `ar`, `es`, `fr`, `ja`).
    *   `voice_profile`: Target speaker profile ID (Default: `vaani_teacher`).
*   **Response**: Binary Audio Stream (`audio/wav`)
*   **Response Headers**:
    *   `Content-Type`: `audio/wav`
    *   `Content-Disposition`: `attachment; filename=speak_<uuid>.wav`
    *   `X-TTS-Engine`: Identifies the executing model (`cache`, `xtts_v2`, `kokoro_onnx`, `pyttsx3`).
    *   `X-TTS-Duration-Seconds`: Generation latency (Float, formatted to 3 decimal places, e.g. `0.533`).

---

## 2. Voice Artifact Schema (Persistent Cache DB)

The persistent cache is managed inside a local SQLite database named `tts_cache.db`.

### 2.1. Deterministic Cache Key
The cache key is computed as the SHA-256 hash of the concatenated payload string:
```python
cache_key = hashlib.sha256(f"{text.strip()}::{language.lower()}::{voice_profile}".encode('utf-8')).hexdigest()
```

### 2.2. Database Table Schema
```sql
CREATE TABLE IF NOT EXISTS tts_cache (
    cache_key TEXT PRIMARY KEY,
    filepath TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 3. Voice Metadata Catalog Schema

Exposed via `GET /v1/tts/voices`.

### 3.1. Response Format (JSON)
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

---

## 4. Voice Telemetry Stats Schema

Metrics collected on Sentinel gateways or SDK wrappers should compile the following structures for telemetry reporting:

| Field | Type | Description |
| :--- | :--- | :--- |
| `total_requests` | Integer | Total number of synthesis requests received. |
| `successful_requests` | Integer | Total successfully processed requests. |
| `failures` | Integer | Total failed requests. |
| `timeouts` | Integer | Total requests aborted due to timeout limit (20s). |
| `cache_hits` | Integer | Total requests served instantly from cache. |
| `gpu_mode` | Boolean | True if the Tier-1 GPU (CUDA) model is online. |
| `cache_hit_ratio` | Float | `cache_hits / total_requests` (rounded to 4 decimal places). |

---

## 5. Client SDK Language Signatures

The distributed SDK client packages must expose the following asynchronous and synchronous method signatures:

### 5.1. Asynchronous Signatures (`VaaniAsyncClient`)
```python
class VaaniAsyncClient:
    def __init__(self, base_url: str, api_key: Optional[str] = None, timeout: float = 20.0):
        ...

    async def synthesize(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> bytes:
        """
        Submits request to /v1/tts/synthesize and returns WAV binary bytes.
        """
        ...
```

### 5.2. Synchronous Signatures (`VaaniClient`)
```python
class VaaniClient:
    def __init__(self, base_url: str, api_key: Optional[str] = None, timeout: float = 20.0):
        ...

    def synthesize(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> bytes:
        """
        Submits request to /v1/tts/synthesize and returns WAV binary bytes synchronously.
        """
        ...
```
