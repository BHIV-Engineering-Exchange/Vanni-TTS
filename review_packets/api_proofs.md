# Review Packet — API Execution Proofs

This document contains empirical log proof of successful REST API executions on the **Vaani V1 Voice Platform Service**.

---

## 1. Health Endpoint (`GET /health`)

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

---

## 2. Synthesis Endpoint (`POST /v1/tts/synthesize`)

### First Request (Cold Synthesis / Cache Miss)
- **Text**: `"This is a live API synthesis test using the Vaani client SDK."`
- **Language**: `"en"`
- **Response HTTP Code**: `200 OK`
- **Headers**:
  - `Content-Type`: `audio/wav`
  - `X-TTS-Engine`: `kokoro_onnx`
  - `X-TTS-Duration-Seconds`: `0.612`
- **Binary Output Size**: `227,372 bytes`

### Second Request (Cached / Cache Hit)
- **Text**: `"This is a live API synthesis test using the Vaani client SDK."`
- **Language**: `"en"`
- **Response HTTP Code**: `200 OK`
- **Headers**:
  - `Content-Type`: `audio/wav`
  - `X-TTS-Engine`: `cache`
  - `X-TTS-Duration-Seconds`: `0.000`
- **Latency**: `< 5ms`

---

## 3. Catalog Endpoints (`GET /v1/tts/voices` & `GET /v1/tts/languages`)

### `GET /v1/tts/voices`
```json
{
  "voices": [
    {
      "name": "Vaani Teacher",
      "id": "vaani_teacher",
      "languages": ["en", "hi", "ar", "es", "fr", "ja"],
      "gender": "Female",
      "age": "Adult"
    }
  ],
  "total": 1
}
```

### `GET /v1/tts/languages`
```json
{
  "languages": ["en", "hi", "ar", "es", "fr", "ja"]
}
```
