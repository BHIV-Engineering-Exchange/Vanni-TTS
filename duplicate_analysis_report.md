# Day 4 — Duplicate Analysis Report: Vaani Sovereign Platform

This report identifies, analyzes, and recommends resolutions for duplicate implementations across the Vaani voice platform codebase and Gurukul integration folders.

---

## 1. Summary of Duplications Detected

We have identified four primary areas of code replication and structural overlap:
1.  **Narrative Divergence Engine modules**: Rule-based clustering scripts copied across the gateway and integration repos.
2.  **FastAPI REST Services**: API gateway files running uvicorn servers on port `8008` with conflicting path schemas.
3.  **Speech Engine Interfaces**: Different models/wrappers loading TTS resources.
4.  **Client request handlers**: Redundant connection setups and exception handlers in client code.

---

## 2. Component Evaluation & Recommendations

### 2.1. Narrative Divergence Detection Logic
*   **Files**:
    *   `cluster_engine.py`
    *   `divergence_engine.py`
    *   `truth_classifier.py`
    *   `verify_determinism.py`
*   **Duplicate Locations**:
    *   [Vanni/sentinel/](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel)
    *   [Gurukul/vaani-engine/](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine)
*   **Recommendation**: **RETIRE** (Remove from both voice directories)
*   **Technical Justification**: These modules process logical statement contradictions and deterministic hash classifications for consensus verification. They have zero relation to audio processing, Speech-to-Text, or Text-to-Speech. Keeping them in the voice directories violates boundary constraints (*"Do not modify governance, reasoning, orchestration, or execution systems"*). They should reside in an independent reasoning registry repo.

---

### 2.2. FastAPI Gateways
*   **Files**:
    *   [sentinel/main.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py)
    *   [vaani-engine/voice_service_api.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/voice_service_api.py)
*   **Recommendation**: **PRESERVE** `sentinel/main.py` as Canonical Gateway; **RETIRE** `voice_service_api.py`.
*   **Technical Justification**:
    *   `sentinel/main.py` integrates persistent caching (`tts_cache.db`), request authentication headers (`VAANI_API_KEY`), and handles REST API routes versioning (`/v1/tts/synthesize`).
    *   `voice_service_api.py` and `vaani-engine/main.py` are older configurations lacking catalog endpoints (`/voices`, `/languages`), persistent DB cache lookups, and authentication.
    *   The redirect runner [vaani-engine/start.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/start.py) should be preserved to redirect calls to the canonical `sentinel/main.py` gateway.

---

### 2.3. Speech Synthesizer Loaders
*   **Files**:
    *   [tts/engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/tts/engine.py)
    *   [vaani-engine/voice_engine_interface.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/voice_engine_interface.py)
*   **Recommendation**: **REPLACE** `voice_engine_interface.py` with `tts/engine.py`.
*   **Technical Justification**:
    *   `voice_engine_interface.py` only implements Coqui XTTS v2. On CPU, inference takes over 8 seconds and can crash under load, and it does not support fallback languages.
    *   `tts/engine.py` implements a hybrid tiered architecture (Coqui XTTS v2 -> Kokoro ONNX CPU -> MMS VITS -> pyttsx3 fallback). It returns speech in under ~200ms on CPU and guarantees fallback support.

---

### 2.4. Python Client SDK
*   **Files**:
    *   [sdk/vaani_sdk/client.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/vaani_sdk/client.py)
    *   Ad-hoc HTTP requests (e.g., in legacy Mitra/Gurukul scripts)
*   **Recommendation**: **PRESERVE** `sdk/vaani_sdk/client.py` as Canonical SDK; **RETIRE** all custom HTTP client code in consumers.
*   **Technical Justification**: Centralizing requests inside the SDK handles HTTP headers, authentication, timeouts, and connection pooling uniformly. Client applications should only import `VaaniClient` or `VaaniAsyncClient` to avoid code drift.
