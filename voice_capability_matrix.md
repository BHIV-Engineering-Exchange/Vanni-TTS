# Day 2 — Capability Mapping Matrix: Vaani Sovereign Voice Platform

This matrix maps and classifies every implemented and required voice capability within the Vaani Sovereign Platform ecosystem.

---

## 1. Capabilities Status Classifications

*   **Implemented**: Fully integrated, functional, and ready for production in the standalone repository.
*   **Partial**: Drafted, basic wrapper available, or has limitations.
*   **Duplicate**: Functionality implemented in multiple locations, causing architectural redundancy.
*   **Experimental**: Prototype code exists but lacks production hardening or test suites.
*   **Missing**: Required capability does not exist in the standalone codebase.

---

## 2. Voice Capability Matrix

| Capability | Status | Code Location | Description / Evidence |
| :--- | :--- | :--- | :--- |
| **Text-to-Speech (TTS)** | **Implemented** | [tts/engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/tts/engine.py) | Tiered offline inference supporting Coqui XTTS v2 (Tier 1), Kokoro ONNX (Tier 2), MMS VITS (Tier 2.5), and pyttsx3 system fallback (Tier 3). |
| **Speech-to-Text (STT)** | **Missing** | [sentinel/main.py#L246-L260](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py#L246-L260) | Endpoint `/v1/stt/transcribe` exists as a placeholder returning `501 Not Implemented`. |
| **Voice APIs** | **Implemented** | [sentinel/main.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py) | Exposes REST HTTP endpoints for synthesize, health status, and supported languages/voices. |
| **Voice Playback** | **Implemented** | [sdk/vaani_sdk/client.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/vaani_sdk/client.py) | SDK clients return complete WAV binary bytes directly to the caller. |
| **Voice Streaming** | **Missing** | [sentinel/main.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py) | Synthesis endpoints return file attachments rather than real-time chunked/SSE streams. |
| **Voice Telemetry** | **Missing** | N/A | No structured metrics logs, query tracing, or latency analytics collections are implemented. |
| **Native Inference** | **Implemented** | [tts/engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/tts/engine.py) | Multi-device execution (CPU/CUDA) using Kokoro ONNX runtime and PyTorch. |
| **Frontend Components** | **Missing** | N/A | UI files reside entirely in Gurukul main frontend repositories; no native Voice UI components in Vanni. |
| **Voice SDKs** | **Implemented** | [sdk/vaani_sdk/client.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/vaani_sdk/client.py) | Reusable `VaaniClient` and `VaaniAsyncClient` library classes packaging request structures and headers. |
| **Runtime Services** | **Implemented** | [deployment/Dockerfile](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/Dockerfile)<br>[deployment/docker-compose.yml](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/docker-compose.yml) | Containerized deployment setups containing OS-level weights, dependencies, and environment definitions. |
| **Translation** | **Duplicate** | [Gurukul/mitra_tts_integration/translator.py](file:///C:/PC/Office%20Projects/Gurukul/mitra_tts_integration/translator.py) | Custom translation logic utilizing Groq API is hardcoded inside Mitra wrapper and not unified in the platform. |
| **Language Detection** | **Duplicate** | [Gurukul/mitra_tts_integration/language_detector.py](file:///C:/PC/Office%20Projects/Gurukul/mitra_tts_integration/language_detector.py) | Text language detection using `langdetect` is embedded in the Mitra integration wrapper. |

---

## 3. Findings Summary
1.  **Core TTS and APIs** are robust and ready.
2.  **Telemetry, real-time Streaming, and STT** represent the major capability gaps.
3.  **Multilingual preprocessing (Translation & Language Detection)** is currently delegated to consumer-specific helper packages (`mitra_tts_integration`) instead of being exposed as modular platform features.
