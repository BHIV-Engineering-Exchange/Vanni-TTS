# Day 11 — Platform Documentation Handbook: Vaani Phase IV

This handbook compiles the documentation for the converged **Vaani Sovereign Voice Platform**, detailing architectures, codebase structures, interface schemas, deployments, and developer workflows.

---

## 1. Directory Structure Map

```
voice-platform/
├── sentinel/
│   ├── main.py         # Canonical REST Gateway, auth, telemetry
│   └── cache.py        # SQLite persistent database cache layer
├── tts/
│   ├── engine.py       # Tiered local model inference execution
│   └── download_models.py # Model weights verification helper
├── sdk/
│   ├── setup.py        # Python library installer
│   └── vaani_sdk/
│       ├── __init__.py # Entry client exports
│       └── client.py   # Synchronous and asynchronous class wrappers
├── deployment/
│   ├── Dockerfile      # Container runtime layout
│   └── docker-compose.yml # Compose maps mapping volume paths
└── docs/
    └── phase_iv/       # Convergence sprint markdown documentations
```

---

## 2. API Contract Summary

The gateway processes the following endpoints:

*   `POST /v1/auth/login`: Issues OAuth bearer tokens to web frontend clients.
*   `POST /v1/tts/synthesize`: REST Text-to-Speech route returning binary WAV payloads.
*   `POST /v1/tts/stream`: HTTP chunked transfer route for real-time speech bytes.
*   `POST /v1/stt/transcribe`: Endpoint for uploading audio files for transcription.
*   `GET /v1/tts/voices` and `/v1/tts/languages`: Return catalogs of active profiles.
*   `GET /v1/telemetry/metrics`: Returns latency stats compliant with Prometheus scrapers.

---

## 3. Development Workflow

### 3.1. Setting Up Local Environment
1.  **Clone & Initialize**:
    ```bash
    git clone https://github.com/Soham20030/Vanni-TTS.git
    cd Vanni-TTS
    python -m venv .venv
    source .venv/bin/activate
    ```
2.  **Dependencies Installation**:
    ```bash
    pip install -r tts/requirements.txt
    pip install -e sdk/
    ```
3.  **Retrieve Weight Binaries**:
    Ensure the kokoro ONNX model weights (`model.onnx` and `voices.bin`) are stored under `tts/weights/`. If missing, execute the download script:
    ```bash
    python tts/download_models.py
    ```

### 3.2. Run the Service
*   **Locally**:
    ```bash
    python sentinel/main.py
    ```
*   **Docker Containerized**:
    ```bash
    cd deployment
    docker-compose up -d --build
    ```

### 3.3. Verify Integration
Verify API endpoints and local model execution:
```bash
python examples/verify_sentinel.py
```

---

## 4. Operational Troubleshooting & Handover

### 4.1. Lockout of Coqui XTTS on CPU
If CUDA is absent, Coqui XTTS v2 takes >8 seconds to process audio. Sentinel will output a degraded health status at `/health`. The tiered engine is designed to automatically redirect CPU syntheses requests to Kokoro ONNX to maintain sub-second response times.

### 4.2. Phonemizer Latency on Windows Hosts
The `phonemizer` dependency uses process execution calls to `espeak-ng` on Windows, causing a ~5-second startup latency. In production, always deploy via Docker where native C libraries (`libespeak-ng.so`) are loaded natively, bypassing this delay.
