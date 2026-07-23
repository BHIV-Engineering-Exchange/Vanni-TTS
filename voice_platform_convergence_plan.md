# Day 6 — Migration & Handover Plan: Vaani Sovereign Platform

This document describes the phased convergence, risk assessment, and rollback procedures required to migrate Gurukul and related integrations from legacy TTS setups to the unified **Vaani Sovereign Voice Platform v1**.

---

## 1. Current State vs. Target State

### 1.1. Current State
*   **Active Gateway**: [Vanni Standalone Sentinel Gateway](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py) on port `8008`.
*   **Redirect Gateway**: Gurukul's [vaani-engine/start.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/start.py) intercepts and forwards local requests to the Vanni standalone gateway.
*   **Redundancies**: Duplicate logical/governance scripts (`cluster_engine.py`, etc.) are mixed inside both `Vanni/sentinel` and `Gurukul/vaani-engine` folders.
*   **Consumer Clients**: Gurukul backend uses the client SDK. Mitra pipeline uses customized HTTP request logic.

### 1.2. Target State
*   **Unified Gateway**: Standalone Vanni Sentinel is deployed via Docker on port `8008`, acting as the single endpoint.
*   **Clean Boundaries**: All duplicate narrative divergence scripts (`cluster_engine.py`, etc.) are retired from both voice repositories.
*   **SDK Standardization**: All clients (Gurukul backend and Mitra pipeline) communicate exclusively using the official `vaani_sdk` package.
*   **Obsolete Cleanups**: Old testing directory [Gurukul/tts_service](file:///C:/PC/Office%20Projects/Gurukul/tts_service) is completely deleted.

---

## 2. Phased Convergence Sequence

```mermaid
graph TD
    P1[Phase 1: Package & Install SDK] --> P2[Phase 2: Refactor Mitra & Legacy Callers]
    P2 --> P3[Phase 3: Purge Duplicate Modules]
    P3 --> P4[Phase 4: Standalone Docker Deployment]
    P4 --> P5[Phase 5: Integration Verification]
```

### Phase 1: Package & Install SDK
1.  Verify the setup configuration inside [sdk/setup.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/setup.py).
2.  Install the SDK package in editable mode inside the Gurukul/Mitra environment:
    ```bash
    pip install -e c:\Users\soham\OneDrive\Desktop\Vanni\sdk
    ```

### Phase 2: Refactor Mitra & Legacy Callers
1.  Open [Gurukul/mitra_tts_integration/tts_provider.py](file:///C:/PC/Office%20Projects/Gurukul/mitra_tts_integration/tts_provider.py).
2.  Replace the custom HTTP request payload and URL assembly code with calls to `VaaniClient` or `VaaniAsyncClient` from `vaani_sdk`.

### Phase 3: Purge Duplicate Modules
1.  **Delete** the narrative divergence detection files from the voice repository:
    *   [c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/cluster_engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/cluster_engine.py)
    *   [c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/divergence_engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/divergence_engine.py)
    *   [c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/truth_classifier.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/truth_classifier.py)
    *   [c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/verify_determinism.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/verify_determinism.py)
2.  **Delete** the legacy test folders:
    *   [C:/PC/Office Projects/Gurukul/tts_service](file:///C:/PC/Office%20Projects/Gurukul/tts_service)

### Phase 4: Standalone Docker Deployment
1.  Start the canonical uvicorn REST gateway using Docker Compose inside the Vanni deployment folder:
    ```bash
    cd c:\Users\soham\OneDrive\Desktop\Vanni\deployment
    docker-compose up -d --build
    ```

### Phase 5: Integration Verification
1.  Run the verification scripts to check API routes and cache hits:
    ```bash
    python c:\Users\soham\OneDrive\Desktop\Vanni\examples\verify_sentinel.py
    ```

---

## 3. Risk Assessment & Mitigations

### 3.1. Risk: Phonemizer Process Overhead on Windows
*   **Impact**: Windows hosts invoke `espeak-ng` process calls, adding a ~5s latency.
*   **Mitigation**: Deploy the Sentinel Gateway inside Linux Docker containers. The container runtime links natively against the shared library `libespeak-ng.so`, eliminating startup overhead.

### 3.2. Risk: Core Engine Inference Timeouts
*   **Impact**: Slow Coqui XTTS CPU execution (>8 seconds) causing connection drops in Gurukul.
*   **Mitigation**: The voice runtime automatically checks device capability. If GPU (CUDA) is absent, it redirects CPU synthesize requests to ONNX Kokoro (under ~150ms) or MMS VITS fallback.

---

## 4. Rollback Plan

### 4.1. Rollback Steps
If critical errors occur during Phase 5 verification:
1.  Stop the docker container:
    ```bash
    docker-compose down
    ```
2.  Restore the orchestrator redirection by launching the local Python gateway process via [vaani-engine/start.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/start.py).
3.  Check API health statuses at `GET http://localhost:8008/health` and logs in `C:\PC\Office Projects\Gurukul\vaani-engine`.
