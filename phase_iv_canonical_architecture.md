# Day 3 — Canonical Platform Architecture: Vaani Phase IV

This document maps the architectural transition of the Vaani Voice Platform from the fragmented multi-repository state to a single, unified canonical architecture serving all BHIV products.

---

## 1. Legacy Fragmented Architecture

Historically, each product had its own custom wrapper or redirection script. The backend and frontends called separate gateways, and models were not unified:

```mermaid
graph TD
    subgraph Legacy Gurukul
        GK[Gurukul App] -->|Calls| GK_VP[voice_provider.py]
        GK_VP -->|Custom API Request| LegacyRedirect[vaani-engine/start.py]
        LegacyRedirect -->|Subprocess Launch| LegacyAPI[voice_service_api.py]
        LegacyAPI -->|Loads| LegacyEngine[voice_engine_interface.py]
        LegacyEngine -->|Runs XTTS| Coqui1[Coqui XTTS v2]
    end

    subgraph Legacy UniGuru
        UG[UniGuru Frontend] -->|Fetches Token & Audio| ExtGateway[vaani-sentinel-gs6x.onrender.com]
        ExtGateway -->|Runs Remote Synthesize| CloudTTS[Cloud/Onrender Service]
    end

    subgraph Legacy Mitra AI
        Mitra[Mitra App] -->|Uses| Mitra_VP[mitra_voice_pipeline.py]
        Mitra_VP -->|Groq API| Groq[Groq Translation]
        Mitra_VP -->|Langdetect| Det[Language Detector]
        Mitra_VP -->|Custom HTTP Request| LegacyAPI
    end
```

### Issues Identified
*   **Split Auth**: UniGuru frontend uses external OAuth/Token endpoints, whereas Gurukul and Mitra use local unauthenticated endpoints.
*   **Duplicate Inference Runtimes**: Local models load Coqui directly without memory sharing or CPU tier fallbacks.
*   **Duplicate Gateways**: API router processes run in duplicate workspaces (`Vanni` vs `Gurukul`).

---

## 2. Canonical Unified Architecture

In the converged state, a single, modular Voice Platform provides all services. All products communicate with the platform via the unified SDK:

```mermaid
graph TD
    subgraph Consuming Products
        GK[Gurukul App] -->|Python Imports| SDK[vaani_sdk Client]
        UG[UniGuru App] -->|Fetch Calls / JS SDK| SDK
        Mitra[Mitra AI] -->|Python Imports| SDK
        Other[UCCIS / SVACS / Robotics] -->|Imports| SDK
    end

    subgraph Voice SDK Client Layer
        SDK -->|REST API over Port 8008| Gateway[Vaani Sentinel Gateway]
    end

    subgraph Canonical Voice Platform (Vaani Sentinel)
        Gateway -->|Endpoint Routing| Auth[Authentication Module]
        Gateway -->|Endpoint Routing| TTS_Route[TTS Synthesize Route]
        Gateway -->|Endpoint Routing| STT_Route[STT Transcribe Route]
        Gateway -->|Endpoint Routing| Telemetry[Telemetry & OpenTelemetry Trace]
        
        TTS_Route -->|SHA-256 Lookup| Cache[SQLite Caching wrapper]
        Cache -->|Cache Miss| Inference[Tiered Voice Runtime Engine]
        
        Inference -->|Tier 1: GPU| XTTS[Coqui XTTS v2]
        Inference -->|Tier 2: CPU| Kokoro[Kokoro ONNX]
        Inference -->|Tier 2.5: CPU| MMS[MMS-TTS VITS]
        Inference -->|Tier 3: CPU| Pyttsx3[pyttsx3 Fallback]
    end

    subgraph Shared Infrastructure
        Cache -->|Lookup / Insert| CacheDB[(tts_cache.db)]
    end
```

### Architectural Advancements
*   **Single SDK Access**: Abstracts endpoint urls, backoffs, authorization tokens, and request formats from the caller.
*   **Consolidated API Gateway**: Sentinel processes routing, security, metrics, health, and cache lookup in one place.
*   **Isolate Reasoning/Governance**: Narrative divergence components (`cluster_engine.py`, etc.) are retired from this platform.
