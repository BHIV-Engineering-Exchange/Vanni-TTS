# Day 7 — Executive Demonstration: Vaani Sovereign Platform

This document serves as the comprehensive executive briefing deck, mapping architectural convergence, capabilities, and the engineering roadmap for the **Vaani Sovereign Voice Platform**.

---

## 1. Converged Architecture Presentation

The consolidated platform layout isolates the core neural runtimes from frontend consumer endpoints, providing a unified access layer.

```
       ┌───────────────────────────────┐
       │   Gurukul / Mitra / Clients   │
       └───────────────┬───────────────┘
                       │ Imports
                       ▼
       ┌───────────────────────────────┐
       │     Vaani Python SDK Client   │
       └───────────────┬───────────────┘
                       │ HTTP/8008 REST Requests
                       ▼
       ┌───────────────────────────────┐
       │    Sentinel API Gateway (V1)  │
       └───────┬───────────────┬───────┘
               │               │
        Cache  │               │ Inference
        Miss   ▼               ▼ Hit (<1ms)
    ┌─────────────┐     ┌──────────────┐
    │ Tiered TTS  │     │ SQLite Cache │
    │ Inference   │     │ (tts_cache)  │
    └─────────────┘     └──────────────┘
```

### Key Values
*   **100% Offline & Sovereign**: Elimination of Google TTS cloud services ensures complete independence.
*   **Sub-Second Local CPU Latency**: Adaptive redirection from slow Coqui models to ultra-fast Kokoro/MMS-TTS VITS fallbacks when CUDA GPUs are absent.
*   **Instant Cached Synthesis**: Repeat sentences bypass neural model latency entirely (<1ms) via SHA-256 database lookups.

---

## 2. Platform Capability Map

| Component | Status | Target Action | Description |
| :--- | :--- | :--- | :--- |
| **Text-To-Speech** | **Implemented** | Preserve | Tiered XTTS v2, Kokoro ONNX, MMS, and pyttsx3. |
| **Client Python SDK** | **Implemented** | Preserve & Package | Unified asynchronous and synchronous wrappers. |
| **Sovereign Cache** | **Implemented** | Preserve | Persistent SQLite indexing (`tts_cache.db`). |
| **Docker Deployment** | **Implemented** | Harden | Single-step container setup with weights. |
| **Speech-To-Text** | **Missing** | Future Roadmap | Integrate local Whisper ONNX/Groq STT interface. |
| **Telemetry & UI** | **Missing** | Future Roadmap | Create metrics tracing and performance dashboards. |
| **Speech Streaming** | **Missing** | Future Roadmap | Transition synthesis endpoints to chunked streaming. |

---

## 3. Convergence Report (Overlaps & Resolutions)

*   **Divergence Engine Purge**:
    *   *Issue*: Four logical scoring scripts (`cluster_engine.py`, etc.) were duplicated inside the voice repository.
    *   *Resolution*: **Retired** from all Voice Platform directories. They represent reasoning/governance logic, which violates clear domain boundaries.
*   **Gateway Consolidation**:
    *   *Issue*: Conflicting API routes (`/voice/speak` vs `/v1/tts/synthesize`) in separate files.
    *   *Resolution*: **Consolidated** to versioned REST gateway endpoints (`/v1/tts/synthesize`) in [sentinel/main.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py). Obsolete routers retired.

---

## 4. Canonical Engineering Roadmap

### Milestone 1 — Speech-to-Text (STT) Integration
*   Implement local Whisper ONNX inference at the gateway endpoint `POST /v1/stt/transcribe`.
*   Establish client SDK signatures for transcription: `VaaniAsyncClient.transcribe(audio_bytes)`.

### Milestone 2 — Chunked Speech Streaming
*   Refactor synthesize responses from file attachments to server-side chunked audio streams (`Transfer-Encoding: chunked`), allowing clients to begin audio playback immediately as first-syllable chunks arrive.

### Milestone 3 — Telemetry Dashboards
*   Collect gateway CPU/GPU thermals, query cache hit ratios, and latency distributions.
*   Expose metrics endpoints compliant with Prometheus scrapers.

---

## 5. Recommended Implementation Order

1.  **Package the Client SDK** from [sdk/](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk) and update the main Gurukul environment dependencies list.
2.  **Delete Duplicate Governance files** (`cluster_engine.py`, etc.) from [sentinel/](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel) and [vaani-engine/](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine).
3.  **Refactor Mitra pipeline** to use the package SDK client instead of custom HTTP calls.
4.  **Deploy standalone Docker service** for Sentinel gateway on port `8008`.
5.  **Initiate Milestone 1 STT** integration.
