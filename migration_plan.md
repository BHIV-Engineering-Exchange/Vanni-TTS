# Phase 1 — Migration Plan: Legacy Vaani to Sovereign Platform V1

This migration plan outlines the steps required to transition consumer applications (Gurukul, UniGuru, Mitra, SVACS) from legacy TTS scripts to the canonical **Vaani Sovereign Voice Platform V1**.

---

## 1. Governance & Extraneous Code Deprecation

### Action Items
- Remove narrative divergence detection logic from `sentinel/` (`cluster_engine.py`, `divergence_engine.py`, `truth_classifier.py`, `verify_determinism.py`).
- Consolidate all gateway logic into `sentinel/main.py`.

---

## 2. Product Consumer Migration

### 2.1 Gurukul Integration
- **Legacy Approach**: Direct invocation of `vaani-engine/voice_service_api.py` or fallback Google Cloud TTS HTTP requests.
- **V1 Migration**:
  1. Install SDK: `pip install -e ./sdk`.
  2. Instantiate `VaaniClient(base_url="http://localhost:8008")`.
  3. Call `client.synthesize(text=prompt, language="hi")`.

### 2.2 UniGuru Integration
- **V1 Migration**:
  1. Use `VaaniAsyncClient` for asynchronous streaming or non-blocking speech synthesis.
  2. Pass `voice_profile="vaani_teacher"` with fallback routing.

### 2.3 Mitra Translation Pipeline Integration
- **Legacy Approach**: Custom HTTP requests with ad-hoc headers to legacy endpoints.
- **V1 Migration**:
  1. Replace custom HTTP boilerplate with `vaani_sdk.VaaniClient`.
  2. Rely on automatic retry logic, header injection, and connection pooling built into `vaani_sdk`.

---

## 3. Rollback & Fail-Safe Strategy

- If the standalone Docker service container is stopped, `VaaniClient` catches `VaaniConnectionError` and can fallback to local `pyttsx3` driver execution or log warning telemetry.
- Caching in SQLite (`tts_cache.db`) ensures zero latency re-synthesis for repeated prompts across all consumer applications.
