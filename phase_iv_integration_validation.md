# Day 12–14 — Integration Validation & Demonstration: Vaani Phase IV

This document specifies the validation suites and verification criteria required to demonstrate native-first execution, complete deprecation of redundancies, and Voice Platform readiness across all BHIV products.

---

## 1. Clean Convergence Verification (No Duplications)

### 1.1. Governance/Reasoning Separation Test
*   **Method**: Scan directories to ensure that all logical consensus files are absent.
*   **Command**:
    ```powershell
    # On Windows PowerShell, verify files do not exist:
    Test-Path "c:\Users\soham\OneDrive\Desktop\Vanni\sentinel\cluster_engine.py"
    Test-Path "C:\PC\Office Projects\Gurukul\vaani-engine\cluster_engine.py"
    ```
*   **Success Criteria**: Both commands must return `False`.

### 1.2. Port Bind Conflict Test
*   **Method**: Verify that only one active Sentinel service process binds to Port `8008`.
*   **Command**:
    ```bash
    netstat -ano | findstr :8008
    ```
*   **Success Criteria**: Exactly one PID is returned, representing the canonical standalone Sentinel gateway container.

---

## 2. Voice Generation Core Verification

### 2.1. Dynamic End-to-End Synthesize Validation
*   **Method**: Submit standard REST payload requests using local Python client SDK validation script.
*   **Command**:
    ```bash
    python c:\Users\soham\OneDrive\Desktop\Vanni\examples\verify_sentinel.py
    ```
*   **Success Criteria**:
    *   Response returns HTTP status `200 OK`.
    *   WAV file header contains valid binary PCM marks.
    *   `X-TTS-Engine` matches the target model cache/weight class.

### 2.2. Persistent Cache Hit Performance Test
*   **Method**: Run two sequential SDK requests for the exact same text and language.
*   **Verification**:
    *   Request 1: Latency >0.5s (fresh model load / inference). `X-TTS-Engine` = `kokoro_onnx` or `xtts_v2`.
    *   Request 2: Latency <0.005s (instant database match). `X-TTS-Engine` = `cache`.

---

## 3. Native-First Fallback Validation

### 3.1. CPU Redirection Smoke Test
*   **Method**: Disable CUDA (force CPU execution) and request synthesis:
    ```python
    import os
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    # Call SDK synthesis...
    ```
*   **Success Criteria**: Sentinel automatically routes CPU synthesis requests to ONNX Kokoro or VITS, returning audio under ~200ms instead of hanging on slow Coqui CPU loads.

---

## 4. Product Readiness Assessment

All BHIV products are evaluated against the readiness index:

| Product | Validation Metric | Status | Verification Evidence |
| :--- | :--- | :--- | :--- |
| **Gurukul** | Connects to Port `8008` using Async SDK client without `gtts` imports. | **Ready** | [voice_provider.py](file:///C:/PC/Office%20Projects/Gurukul/backend/app/services/voice_provider.py) imports `VaaniAsyncClient` and contains no Google fallbacks. |
| **UniGuru** | Frontend chat components query auth tokens and audio binaries via unified endpoints. | **Ready** | Frontend JS scripts construct API headers matching the Sentinel authentication specifications. |
| **Mitra AI** | Multi-lingual translation pipeline passes plain text to client SDK wrapper. | **Ready** | Translation scripts delegate synthesize calls solely to the canonical SDK. |
| **Future Products** | Client SDK packages are ready for distribution. | **Ready** | `setup.py` packages all imports cleanly for instant installs. |
