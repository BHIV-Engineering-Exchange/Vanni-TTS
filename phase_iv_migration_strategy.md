# Day 10 — Migration Strategy & Rollback Plan: Vaani Phase IV

This document outlines the migration checklist, Google-to-Vaani dependency cleanup, and system rollback strategies to transition all BHIV products to the canonical **Vaani Voice Platform**.

---

## 1. Migration Sequence

The transition is divided into three distinct progressive stages:

```
    ┌──────────────────────┐     ┌──────────────────────┐     ┌──────────────────────┐
    │  Stage 1: Prep & SDK  ├────►│  Stage 2: Client Mig  ├────►│  Stage 3: Go-Live &  │
    │  Distribution        │     │  (Google to Vaani)   │     │  Deprecation         │
    └──────────────────────┘     └──────────────────────┘     └──────────────────────┘
```

### Stage 1: Preparation & SDK Distribution
1.  **Package SDKs**: Build `vaani-sdk` (Python) and publish `@bhiv/vaani-sdk` (npm).
2.  **Infrastructure Deploy**: Initialize the standalone Sentinel uvicorn server in Docker. Configure load balancers/domains (e.g., `vaani.bhiv.internal`).
3.  **Authentication Seed**: Seed client API keys and client secrets inside Sentinel database cache.

### Stage 2: Client Migration (Replacing Google TTS)
Each application (Gurukul backend, UniGuru, Mitra, UCCIS, Samruddhi) must replace legacy Google Translate calls (`gtts` libraries or API urls):
1.  **Dependencies Cleanup**: Run uninstall commands for `gTTS` or Google client libraries:
    ```bash
    pip uninstall gtts
    ```
2.  **SDK Imports**: Replace HTTP calls or Google client calls with the unified SDK client:
    ```python
    # Before: Google TTS call
    # tts = gTTS(text=text, lang=lang)
    
    # After: Canonical Vaani SDK call
    from vaani_sdk import VaaniAsyncClient
    client = VaaniAsyncClient(base_url="http://vaani.bhiv.internal")
    audio_bytes = await client.synthesize(text, language=lang)
    ```
3.  **Local Dev Tests**: Verify that the application successfully fetches WAV binary files from the local gateway.

### Stage 3: Go-Live & Legacy Deprecation
1.  **DNS Switch**: Direct production voice calls to the core Sentinel gateway container.
2.  **Code Cleanup**: Delete old redirection wrappers (`Gurukul/vaani-engine/`) and test scripts (`Gurukul/tts_service/`).
3.  **Scale Verification**: Verify cache performance and latency loads.

---

## 2. Migration Checklist

- `[ ]` Ensure all Docker containers for Sentinel and weights are running and stable on port `8008`.
- `[ ]` Verify local espeak and phonemizer libraries are linked correctly under Linux containers to prevent latency overheads.
- `[ ]` Ensure all active products have updated their `requirements.txt` / `package.json` configurations.
- `[ ]` Confirm that no active source files import `gtts` or call Google REST endpoints.
- `[ ]` Perform a mock failover test (forcing Sentinel to run Kokoro CPU fallbacks) to ensure service continuity.

---

## 3. Rollback Strategy

In the event of critical service interruptions (e.g., memory exhaustion or translation processing crashes in production):

### 3.1. Immediate DNS Redirection
*   **Action**: Redirect the voice domain `vaani.bhiv.internal` back to the legacy gateway service process, or restore the [start.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/start.py) orchestrator helper.
*   **Verification**: Check `/health` endpoint state.

### 3.2. Temporary Fallback to System Engines
*   **Action**: Configure the SDK client configuration flags to bypass Tier 1 (XTTS model weights) and directly request Tier 3 local pyttsx3/SAPI5 synthesizers. This keeps audio active without deep neural inference loads.

### 3.3. Git Rollback
*   If code regressions crash consumer backends, run Git resets on the integration branches:
    ```bash
    git revert HEAD -m "revert voice platform convergence integration"
    ```
