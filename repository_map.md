# Phase 1 — Repository Map: Vaani V1 Voice Platform

This document catalogues all files and directories in the Vaani workspace, identifying active modules, duplicate implementations, obsolete code, and module boundaries.

---

## Directory & File Classification

### 1. Active Core Platform Service Modules (Canonical)
- **`sentinel/main.py`**: FastAPI Gateway exposing REST endpoints (`/v1/tts/synthesize`, `/v1/tts/voices`, `/v1/tts/languages`, `/health`, `/v1/stt/transcribe`).
- **`sentinel/cache.py`**: SQLite persistent voice artifact caching system (`tts_cache.db`).
- **`tts/engine.py`**: Tiered offline native TTS inference engine (Coqui XTTS v2, Kokoro ONNX, MMS-TTS VITS, pyttsx3 fallback).
- **`tts/download_models.py`**: Automated weight downloader for local execution.
- **`sdk/vaani_sdk/client.py`**: Unified async & sync Python SDK (`VaaniClient`, `VaaniAsyncClient`).
- **`sdk/setup.py`**: Packaging configuration for `vaani_sdk`.
- **`deployment/Dockerfile` & `deployment/docker-compose.yml`**: Docker container configuration.

### 2. Duplicated / Extraneous Modules (Targeted for Retirement)
- **`sentinel/cluster_engine.py`**: Narrative divergence clustering script (Non-voice / Governance code).
- **`sentinel/divergence_engine.py`**: Contradiction processing script (Non-voice / Governance code).
- **`sentinel/truth_classifier.py`**: Truth classification rule engine (Non-voice / Governance code).
- **`sentinel/verify_determinism.py`**: Deterministic hashing script (Non-voice / Governance code).

### 3. Obsolete Legacy Files
- Legacy standalone test scripts lacking structured telemetry or persistent DB cache.

### 4. Missing / Future Expansion Modules (Phase 8 Foundation)
- **`stt/`**: Speech-to-Text module layout & Whisper engine stubs (Marked `[PLANNED / NOT IMPLEMENTED]`).

---

## Audit Table

| File Path | Status | Action | Target Location |
| :--- | :--- | :--- | :--- |
| `sentinel/main.py` | Active | Preserve & Enhance | `sentinel/main.py` |
| `sentinel/cache.py` | Active | Preserve & Enhance | `sentinel/cache.py` |
| `sentinel/cluster_engine.py` | Duplicate | Retire / Remove | N/A (Governance) |
| `sentinel/divergence_engine.py` | Duplicate | Retire / Remove | N/A (Governance) |
| `sentinel/truth_classifier.py` | Duplicate | Retire / Remove | N/A (Governance) |
| `sentinel/verify_determinism.py` | Duplicate | Retire / Remove | N/A (Governance) |
| `tts/engine.py` | Active | Refactor modularly | `tts/engine.py` |
| `sdk/vaani_sdk/client.py` | Active | Preserve | `sdk/vaani_sdk/` |
| `deployment/*` | Active | Preserve & Enhance | `deployment/` |
