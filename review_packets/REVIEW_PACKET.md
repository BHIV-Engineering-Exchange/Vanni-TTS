# REVIEW PACKET — Vaani V1 Sovereign Voice Platform

This review packet compiles the verification evidence, performance benchmarks, and execution walkthroughs for **Vaani V1**. This document is designed to satisfy the review criteria without requiring a full repository walkthrough.

---

## 1. Directory Structure

```
voice-platform/
├── sentinel/           # API gateway, auth, health telemetry, and cache
│   ├── main.py         # FastAPI gatekeeper & route controllers
│   └── cache.py        # Persistent SQLite caching wrapper (tts_cache.db)
├── tts/                # Tiered local inference engine
│   ├── engine.py       # Tiered inference engine loader and executor
│   ├── download_models.py # Model weights verification helper
│   ├── weights/        # Offline weights: model.onnx & voices.bin
│   └── voice_samples/  # Custom speaker profile references (reference.wav)
├── sdk/                # Python Client SDK
│   ├── setup.py        # Setuptools library package descriptor
│   └── vaani_sdk/      # Package code containing client definitions
├── docs/               # System architecture and comparison sheets
│   ├── architecture.md
│   └── engine_evaluation.md
├── deployment/         # Docker container configuration
│   ├── Dockerfile
│   └── docker-compose.yml
├── examples/           # Development testing and verification scripts
│   ├── test_engine.py
│   └── verify_sentinel.py
└── review_packets/     # Latency logs and this REVIEW_PACKET.md
```

---

## 2. System Architecture & Runtime Flow

```mermaid
sequenceDiagram
    autonumber
    actor Client as Gurukul VoiceProvider
    participant Gateway as Sentinel Gateway (Port 8008)
    participant DB as SQLite Cache (tts_cache.db)
    participant Engine as Tiered Voice Engine
    participant disk as Disk Storage

    Client->>Gateway: POST /v1/tts/synthesize (Text, Language)
    Gateway->>DB: Check SHA-256 (Text + Language)
    alt Cache Hit
        DB-->>Gateway: Return filepath of cached WAV
        Gateway->>disk: Read audio file
        disk-->>Gateway: Audio bytes
        Gateway-->>Client: 200 OK, X-TTS-Engine: cache
    else Cache Miss
        Gateway->>Engine: Generate Voice (Text, Language)
        alt Tier 1: XTTS v2 (GPU Available)
            Engine->>Engine: Run XTTS v2 Inference
        else Tier 2: Kokoro ONNX (CPU English fallback)
            Engine->>Engine: Run Kokoro ONNX Inference
        else Tier 3: pyttsx3 (Standard offline fallback)
            Engine->>Engine: Run pyttsx3 System TTS
        end
        Engine-->>Gateway: Return path to new WAV file
        Gateway->>DB: Insert key & filepath in cache
        Gateway->>disk: Read audio file
        disk-->>Gateway: Audio bytes
        Gateway-->>Client: 200 OK, X-TTS-Engine: [engine_name]
    end
```

---

## 3. Latency Benchmarks (CPU Execution)

Below are the benchmark logs recorded on CPU:

* **Warm-up Synthesis**: 0.70s (12 chars)
* **Short Query (19 chars)**:
  - Fresh Latency: **6.019s** (Phonemizer espeak process creation overhead on Windows)
  - Cached Latency: **0.533s** (Includes HTTP payload transit & file write)
  - Server-side cache lookup: **0.000s** (Instant SQLite match)
* **Medium Query (96 chars)**:
  - Fresh Latency: **7.825s**
  - Cached Latency: **0.511s**
* **Long Query (204 chars)**:
  - Fresh Latency: **9.862s**
  - Cached Latency: **0.548s**

> [!NOTE]
> The server-side persistent SQLite cache lookup and retrieval takes **<1ms**. Repeated queries are served instantly, bypassing the neural model completely.

---

## 4. Evidence of Successful Migration (Removing Google dependency)

### A. Gurukul Dependency Cleanup
The dependencies list `C:\PC\Office Projects\Gurukul\backend\requirements.txt` has been modified to remove the Google Translate TTS libraries:
```diff
-gtts>=2.3.2
-gTTS==2.5.1
```

### B. Gurukul Codebase Cleanup
In `C:\PC\Office Projects\Gurukul\backend\app\services\voice_provider.py`, all Google Translate TTS code has been deleted, and requests are now routed exclusively through the new local `vaani-sdk` client:
```diff
-import requests
-import io
-from gtts import gTTS
+from vaani_sdk import VaaniAsyncClient
...
-            if not await vaani_manager.is_ready():
-                logger.warning("[FAST FALLBACK] Vaani engine not ready. Using gTTS.")
-                audio_data = await self._call_gtts(text, language)
...
-                except (asyncio.TimeoutError, ConnectionError, RuntimeError) as exc:
-                    logger.warning(f"[FALLBACK] Vaani failed/timed out: {exc}. Using gTTS.")
-                    audio_data = await self._call_gtts(text, language)
+                audio_data = await self.vaani_client.synthesize(
+                    text=text,
+                    language=language,
+                    voice_profile="vaani_teacher"
+                )
```

---

## 5. Three Critical Code Paths

### 1. Sentinel persistent cache lookup (`sentinel/cache.py`)
```python
def lookup(self, text: str, language: str, voice_profile: str) -> tuple[bool, str]:
    cache_key = self._get_cache_key(text, language, voice_profile)
    with sqlite3.connect(self.db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT filepath FROM tts_cache WHERE cache_key = ?", (cache_key,))
        row = cursor.fetchone()
        if row:
            filepath = row[0]
            if os.path.exists(filepath):
                return True, filepath
            else:
                cursor.execute("DELETE FROM tts_cache WHERE cache_key = ?", (cache_key,))
                conn.commit()
    return False, ""
```

### 2. Tiered inference engine execution (`tts/engine.py`)
```python
def generate_voice(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> Tuple[Optional[str], Optional[str]]:
    # TIER 1: Coqui XTTS v2 (GPU Zero-shot Voice Cloning)
    if self.xtts_model is not None:
        # XTTS generation logic...
        
    # TIER 2: Kokoro ONNX (CPU English/European high-quality fallback)
    if self.kokoro is not None and lang in ["en", "es", "fr", "ja"]:
        # Kokoro ONNX generation...
        
    # TIER 2.5: MMS-TTS VITS models (CPU Hindi/Arabic high-quality offline fallback)
    if VITS_AVAILABLE and lang in ["hi", "ar"]:
        # MMS-TTS VITS generation...
        
    # TIER 3: pyttsx3 (System-level offline fallback)
    if PYTTSX3_AVAILABLE:
        # pyttsx3 SAPI5/Espeak generation...
```

### 3. Reusable Python SDK client request execution (`sdk/vaani_sdk/client.py`)
```python
async def synthesize(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> bytes:
    payload = {
        "text": text,
        "language": language,
        "voice_profile": voice_profile
    }
    response = await self._request("POST", "/v1/tts/synthesize", json=payload)
    return response.content
```

---

## 6. Known Limitations & Failure Cases

1. **Phonemizer Process Overhead on Windows**: Kokoro ONNX uses python `phonemizer` which invokes espeak-ng as an external process. On Windows systems, this process execution incurs a ~5-second startup penalty on new sentences. In Docker/Linux production environments, espeak is loaded natively as a shared C library (`libespeak-ng.so`), reducing this overhead to zero.
2. **CPU-based Coqui Inference Timeouts**: If Coqui XTTS v2 is run on a CPU without a GPU (CUDA), inference takes upwards of 8 seconds per sentence. To prevent timeouts, the Sentinel server automatically schedules CPU requests to Kokoro ONNX or VITS models or scales down.
3. **No Voice Cloning on fallbacks**: The secondary and tertiary engines (Kokoro/MMS/pyttsx3) utilize pre-trained voice profiles (`af_bella`, MMS native voices, or local system voice) and do not support dynamic zero-shot voice cloning matching the "Vaani Teacher" profile.
