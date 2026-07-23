# Day 4 — Boundary Definition & Ownership Matrix: Vaani Phase IV

This document defines the strict operational boundaries, responsibilities, and constraints for each module in the converged Vaani Voice Platform.

---

## 1. Module Ownership Matrix

| Module | What It Owns (Responsibilities) | What It Explicitly Does NOT Own |
| :--- | :--- | :--- |
| **Vaani Sentinel (Gateway)** | *   FastAPI REST routing endpoints.<br>*   Request authentication & bearer token validation.<br>*   Global input size guardrails (5000 char validation).<br>*   Telemetry metrics and OpenTelemetry request-tracing headers. | *   Logical statement clustering or consensus scoring.<br>*   Model loading and weight management.<br>*   Text translation or preprocessing. |
| **Vaani TTS (Inference Engine)** | *   Loading tiered model weights (Coqui XTTS v2, Kokoro, VITS).<br>*   Allocating inferences between GPU (CUDA) and CPU.<br>*   Synthesizing raw text into output WAV binary files. | *   Database persistent caching queries.<br>*   API routing logic or HTTP status responses.<br>*   Client connection retry rules. |
| **Vaani STT (Speech-to-Text)** | *   Speech recognition API contracts and endpoints.<br>*   Local Whisper ONNX inference executions. | *   Text translation or language correction.<br>*   Conversational logic or LLM chat history. |
| **Voice SDK** | *   Connection pooling and network timeout logic.<br>*   Auto-retry with exponential backoff.<br>*   Sync/Async classes mapping parameters to JSON payloads. | *   Caching bytes in local client memory (delegated to application integrations).<br>*   Direct model weight imports. |
| **Shared Infrastructure** | *   SQLite database caching schemas (`tts_cache.db`).<br>*   SHA-256 cache key calculation logic.<br>*   Docker compose files, ports binding, and container volumes. | *   Client-side authentication logic.<br>*   Product-specific configuration environment files (e.g. `.env.production` of UniGuru). |

---

## 2. Strict Boundary Rules

### 2.1. Rule 1: No Business Logic in the Gateway
The Sentinel Gateway only parses HTTP payloads, validates parameters, checks tokens, and logs metrics. It must never perform translation (which uses Groq API) or language detection. If a client needs translation, they must call a pre-processing translation service before calling Sentinel.

### 2.2. Rule 2: Complete Separation of Governance / Narrative Divergence
The narrative divergence engines (`cluster_engine.py`, etc.) evaluate the truth classification and logical stability of statements. To satisfy domain boundaries (*"Do not modify governance, reasoning, orchestration, or execution systems"*), these files are completely retired from the Voice Platform and must be hosted inside the sovereign registry service.

### 2.3. Rule 3: Client-Side SDK Independence
The SDK abstracts network protocols (`httpx` / HTTP REST over port `8008`) from the consumer apps. The client applications (Gurukul, UniGuru) must never make raw HTTP calls to Sentinel and must communicate *only* by importing `vaani_sdk`.
