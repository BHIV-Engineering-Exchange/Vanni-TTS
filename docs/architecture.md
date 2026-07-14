# Vaani V1 Sovereign Voice Platform Architecture

This document describes the design, API specs, and development workflow for **Vaani V1**, a fully offline sovereign Text-to-Speech (TTS) engine and platform.

---

## 1. System Architecture

```mermaid
graph TD
    Client[Gurukul Backend / Consumer App] -->|Imports| SDK[Vaani Python Client SDK]
    SDK -->|REST API over HTTP/8008| Gateway[Sentinel API Gateway]
    
    subgraph Vaani Sovereign Platform
        Gateway -->|Lookup| Cache[(Persistent SQLite Cache)]
        Gateway -->|Miss| Engine[Tiered Local Inference Engine]
        
        Engine -->|Tier 1| XTTS[Coqui XTTS v2 Model]
        Engine -->|Tier 2| Kokoro[Kokoro ONNX Runtime]
        Engine -->|Tier 2.5| MMS[MMS-TTS VITS Models]
        Engine -->|Tier 3| SystemTTS[pyttsx3 Fallback]
    end
    
    XTTS -->|Audio WAV| Cache
    Kokoro -->|Audio WAV| Cache
    MMS -->|Audio WAV| Cache
    SystemTTS -->|Audio WAV| Cache
    Cache -->|Serve Binary Stream| Client
```

### Key Architectural Layers
1. **Vaani Client SDK**: A reusable client library that handles connection pooling, linear retries with backoff, and exception parsing. Consumer applications (Gurukul, UCCIS, etc.) interact *only* with this SDK, isolating them from the underlying API routes and model runtime.
2. **Sentinel API Gateway**: A FastAPI-based HTTP server managing endpoint security, request parameter validation, detailed health checks, and metrics collection.
3. **Persistent SQLite Cache**: A database (`tts_cache.db`) indexing SHA-256 hashes of input queries (text, language, and voice profile) to prevent redundant neural inference calls.
4. **Tiered Inference Engine**:
   - **XTTS v2 (Coqui)**: Zero-shot voice cloner. Selected for high-fidelity multi-lingual synthesis.
   - **Kokoro ONNX**: High-quality, ultra-lightweight CPU synthesis (~150ms) for English, French, Spanish, Japanese.
   - **MMS-TTS (VITS)**: Facebook MMS VITS neural models for high-quality offline Hindi and Arabic fallback synthesis on CPU.
   - **pyttsx3**: System-level local fallback.

---

## 2. Directory Structure Map

```
voice-platform/
├── sentinel/
│   ├── main.py         # FastAPI gatekeeper, routers, auth, health telemetry
│   └── cache.py        # SQLite persistent database cache layer
├── tts/
│   ├── engine.py       # Tiered inference engine loader and executor
│   ├── download_models.py # Model weights validation & download helper
│   ├── weights/        # Kokoro ONNX model weights (model.onnx, voices.bin)
│   ├── voice_samples/  # Custom speaker profile reference (reference.wav)
│   └── audio_samples/  # Local temporary output directory for WAV files
├── sdk/
│   ├── setup.py        # Setuptools installer for the Python SDK package
│   └── vaani_sdk/
│       ├── __init__.py # Entry exports (VaaniClient, VaaniAsyncClient)
│       └── client.py   # Asynchronous and synchronous SDK client classes
├── docs/
│   ├── engine_evaluation.md # Deep evaluation of offline TTS engines
│   └── architecture.md # This architecture & onboarding document
├── deployment/
│   ├── Dockerfile      # Slim container setup
│   └── docker-compose.yml # Compose layout mapping volumes and variables
└── examples/
    ├── test_engine.py  # Local python engine test verification
    └── verify_sentinel.py # Live SDK integration verification
```

---

## 3. Platform API Documentation

Sentinel exposes the following RESTful API endpoints on port `8008`:

### Health Check
* **Route**: `GET /health`
* **Response**:
```json
{
  "status": "healthy",
  "device": "cpu",
  "device_name": "cpu",
  "model_loaded": true,
  "engines": {
    "xtts_v2": false,
    "kokoro_onnx": true,
    "pyttsx3": true
  }
}
```

### Text-to-Speech Synthesize
* **Route**: `POST /v1/tts/synthesize`
* **Headers**: `Authorization: Bearer <VAANI_API_KEY>` (Optional/if configured)
* **Request Payload**:
```json
{
  "text": "Hello, this is a test of Vaani V1.",
  "language": "en",
  "voice_profile": "vaani_teacher"
}
```
* **Response**: Binary audio stream (`audio/wav`), with custom headers:
  - `X-TTS-Engine`: The specific model used (e.g. `kokoro_onnx`, `xtts_v2`, `pyttsx3`, or `cache`).
  - `X-TTS-Duration-Seconds`: Generation latency.

### Voices Catalog
* **Route**: `GET /v1/tts/voices`
* **Response**:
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

### Languages Catalog
* **Route**: `GET /v1/tts/languages`
* **Response**:
```json
{
  "languages": ["en", "hi", "ar", "es", "fr", "ja"]
}
```

### Transcribe Speech (Future STT)
* **Route**: `POST /v1/stt/transcribe`
* **Status**: `501 Not Implemented` (Placeholder interface definition ready for STT phase).

---

## 4. Developer Onboarding

### Setup Virtual Environment
```bash
# Clone the repository and navigate to root
cd voice-platform

# Create virtual environment
python -m venv .venv
source .venv/bin/activate # On Windows: .venv\Scripts\activate

# Install requirements
pip install -r tts/requirements.txt
pip install -e sdk/
```

### Run Sentinel Server
```bash
# Run locally
python sentinel/main.py
```

### Test Integration
```bash
# Verify local python engine works
python examples/test_engine.py

# Verify REST API endpoints and SDK works
python examples/verify_sentinel.py
```
