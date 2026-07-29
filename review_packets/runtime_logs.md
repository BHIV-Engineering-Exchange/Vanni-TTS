# Review Packet — Platform Runtime & Initialization Logs

This document presents empirical runtime initialization logs from the **Vaani V1 Engine**.

---

## Startup Log Trace

```
INFO:VaaniSentinel:Initializing Vaani Sentinel Gateway on port 8008...
INFO:VaaniVoiceEngine:Initializing Kokoro ONNX...
INFO:VaaniVoiceEngine:Kokoro ONNX initialized successfully.
INFO:VaaniVoiceEngine:Initializing pyttsx3 fallback...
INFO:VaaniVoiceEngine:pyttsx3 initialized successfully.
INFO:VaaniCache:Connected to persistent SQLite cache at tts_cache.db.
INFO:uvicorn.error:Application startup complete. Uvicorn running on http://0.0.0.0:8008 (Press CTRL+C to quit)

INFO:VaaniSentinel:Synthesizing text: Welcome back students. Today we will explore... (Len: 87) | Lang: en
INFO:VaaniVoiceEngine:[TIER 2] Synthesizing via Kokoro ONNX | Lang: en-us
INFO:VaaniSentinel:Synthesized successfully in 0.61s. Size: 255020 bytes.

INFO:VaaniSentinel:Synthesizing text: Welcome back students. Today we will explore... (Len: 87) | Lang: en
INFO:VaaniSentinel:[CACHE HIT] Returning cached audio from disk: C:\Users\soham\OneDrive\Desktop\Vanni\tts\audio_samples\kokoro_2f18a.wav
INFO:VaaniSentinel:Served from cache successfully. Size: 255020 bytes.
```
