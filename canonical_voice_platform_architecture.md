# Day 3 — Canonical Voice Platform Architecture: Vaani Sovereign Platform

This document describes the unified canonical architecture for **Vaani V1**, establishing strict boundaries between the Voice Runtime, Service API, client SDK, integration adapters, and shared database infrastructure.

---

## 1. System Block Architecture

The platform is structured into five distinct operational layers to isolate model runtimes from client applications and ensure sovereign, offline capability.

```mermaid
graph TD
    subgraph Integration Layer
        GK[Gurukul Backend] -->|Uses| GK_VP[voice_provider.py]
        Mitra[Mitra AI] -->|Uses| Mitra_VP[mitra_voice_pipeline.py]
    end

    subgraph Client SDK Layer
        GK_VP -->|Invocations| SDK[vaani_sdk: client.py]
        Mitra_VP -->|Invocations| SDK
    end

    subgraph Voice Service API Layer
        SDK -->|REST API over HTTP/8008| Sentinel[Sentinel Gateway: main.py]
    end

    subgraph Shared Infrastructure Layer
        Sentinel -->|SHA-256 Lookup| Cache[SQLite Cache: cache.py]
        Cache -->|Index Match| CacheDB[(tts_cache.db)]
        CacheDB -->|Serve WAV from Disk| Sentinel
    end

    subgraph Voice Runtime Layer
        Sentinel -->|Cache Miss| Engine[Tiered Inference Engine: engine.py]
        Engine -->|Tier 1: GPU| XTTS[Coqui XTTS v2 Model]
        Engine -->|Tier 2: CPU| Kokoro[Kokoro ONNX Runtime]
        Engine -->|Tier 2.5: CPU| MMS[MMS-TTS VITS Models]
        Engine -->|Tier 3: CPU| SystemTTS[pyttsx3 Fallback]
    end

    XTTS -->|Write WAV| CacheDB
    Kokoro -->|Write WAV| CacheDB
    MMS -->|Write WAV| CacheDB
    SystemTTS -->|Write WAV| CacheDB
```

---

## 2. Component Layer Specifications

### 2.1. Voice Runtime Layer
Loads and runs the neural weight inference offline. It supports tiered fallbacks based on hardware and target language:
*   **Tier 1 — Coqui XTTS v2**: Loaded when CUDA is available. Selected for zero-shot voice cloning matching the `vaani_teacher` speaker profile (`reference.wav`).
*   **Tier 2 — Kokoro-82M ONNX**: Ultra-lightweight CPU fallback (~150ms latency) for English and European languages.
*   **Tier 2.5 — MMS-TTS VITS**: Lightweight CPU VITS fallback for Hindi (`hi`) and Arabic (`ar`) fallback.
*   **Tier 3 — pyttsx3**: System-level local SAPI5/Espeak engine. Included as a low-quality safety net to ensure speech is always returned.

### 2.2. Voice Service API Layer (Sentinel Gateway)
A FastAPI-based REST API hosting the web service on port `8008`:
*   Validates input text limits (5000 character maximum boundary).
*   Enforces authentication via `VAANI_API_KEY` checks.
*   Resolves cached outputs and coordinates tiered engine synthesis.
*   Exposes `/health`, `/v1/tts/synthesize`, `/v1/tts/voices`, and `/v1/tts/languages`.

### 2.3. Client SDK Layer (`vaani_sdk`)
A reusable python client library distributed to developers:
*   [VaaniClient](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/vaani_sdk/client.py) (synchronous HTTP client wrapper).
*   [VaaniAsyncClient](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/vaani_sdk/client.py) (asynchronous HTTP client wrapper using `httpx`).
*   Standardizes connection timeouts, authorization header injections, and exceptions parsing.

### 2.4. Integration Layer (Adapters)
Local scripts wiring consumer applications (Gurukul, Mitra) to the client SDK:
*   **Gurukul Voice Provider**: Manages backend routing, retry loops, in-memory caches, and concurrency semaphores.
*   **Mitra Voice Pipeline**: Coordinates Groq API translation and `langdetect` language categorization prior to submitting voice requests to the SDK.

### 2.5. Shared Infrastructure Layer
*   **SQLite Cache (`tts_cache.db`)**: Maps SHA-256 hashes of `(text + language + voice_profile)` to localized WAV files, ensuring repeated requests are answered in under `<1ms` without model execution.
*   **Docker Workspace**: Encapsulates weights, phonemizer espeak libraries, and the server package for single-step deployments.
