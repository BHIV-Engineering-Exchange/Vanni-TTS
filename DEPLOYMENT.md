# Vaani Sovereign Voice Platform — Production Deployment Guide

**Status:** Production Ready  
**Subsystem:** Sovereign Text-to-Speech (TTS), Voice SDK, HIAS Voice Companion  
**Service:** FastAPI Sentinel API Gateway & Tiered Inference Engine  
**Host Port:** `8016` (Container Internal Port: `8016`)

---

## 1. Executive Summary & Architecture

The **Vaani Sovereign Voice Platform** provides high-quality, local speech synthesis with tiered execution:
1. **Tier 1 (XTTS v2)**: Neural voice cloning and multilingual generation (GPU accelerated if available).
2. **Tier 2 (Kokoro ONNX)**: Ultra-fast, lightweight CPU synthesis for English (`model.onnx` + `voices.bin`).
3. **Tier 3 (pyttsx3)**: Lightweight system offline fallback.

```
                  ┌────────────────────────────────────────┐
                  │    Ecosystem Clients (Gurukul, etc.)   │
                  └───────────────────┬────────────────────┘
                                      │
                         HTTP POST /v1/tts/synthesize
                                      ▼
                  ┌────────────────────────────────────────┐
                  │      Vaani Sentinel Gateway (8016)     │
                  └─────────┬───────────────────┬──────────┘
                            │                   │
                     [Cache Hit (<1ms)]  [Cache Miss]
                            │                   │
                            ▼                   ▼
                  ┌──────────────────┐ ┌───────────────────┐
                  │ SQLite Cache DB  │ │   Tiered Engine   │
                  │  (tts_cache.db)  │ │ (XTTS/Kokoro/pyt) │
                  └──────────────────┘ └───────────────────┘
```

---

## 2. Production VM Deployment & CI/CD Pipeline

Vaani is deployed onto the remote production VM using automated GitHub Actions CI/CD (`.github/workflows/cicd.yml`).
No `.env` file is required for deployment; the service is fully self-contained with sensible production defaults.

### Architecture Overview
- **Container Name**: `bhiv_vaani_sentinel`
- **Docker Image**: `bhiv/vaani-sentinel:<short_sha>` and `bhiv/vaani-sentinel:latest`
- **Port Mapping**: `8016:8016`
- **Deployment Path on VM**: `~/VAANI_TTS`
- **Compose Template**: `docker-compose.production.template.yml`
- **Persistent Volumes**:
  - `vaani_weights`: Model weights for ONNX (`/app/tts/weights`)
  - `vaani_audio_samples`: Generated WAV cache directory (`/app/tts/audio_samples`)
  - `vaani_model_cache`: Coqui XTTS cached models (`/root/.local/share/tts`)

### Required GitHub Secrets
| Secret Name | Description | Example / Target |
|---|---|---|
| `DOCKER_USERNAME` | Docker Hub username | `bhiv` |
| `DOCKER_PASSWORD` | Docker Hub access token | `dckr_pat_...` |
| `VM_IP` | Remote VM IP address | Target VM IPv4 |
| `VM_PORT` | SSH Port | `22` |
| `VM_USERNAME` | SSH username | `ubuntu` / `azureuser` |
| `VM_PASSWORD` | SSH password | `<vm-password>` |

### CI/CD Pipeline Workflow
1. **`validate`**: Injects commit SHA into `docker-compose.production.template.yml` and validates compose configuration without requiring any `.env` file.
2. **`build`**: Builds the multi-stage Docker image and pushes tags to Docker Hub.
3. **`deploy`**:
   - Copies deployment archive (`docker-compose.production.template.yml`) to VM via SSH/SCP.
   - Restores persistent `docs/RELEASE_HISTORY.md` from `/var/tmp/VAANI_TTS/`.
   - Runs `docker compose pull` and starts container stack.
   - Executes a 12-iteration polling healthcheck on `http://localhost:8016/health`.
   - Prunes old Docker images (`--filter "until=168h"`).
   - Appends release event to `docs/RELEASE_HISTORY.md` and backs it up.
4. **`rollback`**:
   - Automatically executes if deployment or health check fails.
   - Extracts the last healthy Git SHA from `docs/RELEASE_HISTORY.md` and restores the previous image on port `8016`.

---

## 3. Quick Start & Execution Runbook

### Local Development (Python Virtual Environment)
```bash
# 1. Create and activate venv
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate    # Linux/macOS

# 2. Install dependencies & SDK
pip install -r tts/requirements.txt
pip install kokoro-onnx soundfile httpx
pip install -e sdk

# 3. Start Sentinel API Server (Default Port: 8016)
python sentinel/main.py
```

### Docker Local Build & Execution
```bash
# Build image
docker build -t bhiv/vaani-sentinel:latest .

# Run container
docker run -d --name bhiv_vaani_sentinel -p 8016:8016 \
  -e COQUI_TOS_AGREED=1 \
  -v $(pwd)/tts/weights:/app/tts/weights \
  -v $(pwd)/tts/audio_samples:/app/tts/audio_samples \
  bhiv/vaani-sentinel:latest
```

### Docker Compose
```bash
docker compose up -d
```

---

## 4. Endpoints & API Contract Verification

### Health & Telemetry Probe
```bash
curl http://localhost:8016/health
```
**Response**:
```json
{
  "status": "healthy",
  "device": "cpu",
  "device_name": "cpu",
  "model_loaded": true,
  "engines": {
    "xtts_v2": false,
    "kokoro_onnx": true,
    "pyttsx3": true
  }
}
```

### Voices Catalog
```bash
curl http://localhost:8016/v1/tts/voices
```

### Supported Languages Catalog
```bash
curl http://localhost:8016/v1/tts/languages
```

### Speech Synthesis
```bash
curl -X POST http://localhost:8016/v1/tts/synthesize \
  -H "Content-Type: application/json" \
  -d '{"text": "Vaani sovereign speech synthesis online.", "language": "en", "voice_profile": "vaani_teacher"}' \
  --output test_voice.wav
```

### Automated Production Verification Suite
Run the included verification suite:
```bash
python validate_production.py http://localhost:8016
```

---

## 5. Weights & Cache Management

- **Kokoro ONNX Weights**: Place `model.onnx` and `voices.bin` in `tts/weights/` to enable Tier 2 CPU synthesis.
- **XTTS v2 Neural Weights**: Downloaded on first boot to `/root/.local/share/tts` (~2GB, cached in Docker volume).
- **Persistent SQLite Cache**: Stores synthesis hash lookups in `tts_cache.db`.
