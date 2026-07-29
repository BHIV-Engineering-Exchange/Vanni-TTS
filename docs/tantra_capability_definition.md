# Phase 5 — TANTRA Capability Integration & Fabric Definition

This document defines the architectural placement, execution boundaries, and contracts of the **Vaani Voice Platform Service** within the TANTRA Ecosystem and BHIV Capability Fabric.

---

## 1. Taxonomic Classification

- **Domain**: Speech Infrastructure & Multimodal Interaction
- **Capability Fabric Layer**: Platform Service
- **Capability Identifier**: `capability.voice.vaani.v1`
- **Canonical Service Name**: `Vaani Sovereign Voice Platform Service`

---

## 2. Upstream and Downstream Systems

```
+-------------------------------------------------------------------+
|                       UPSTREAM CONSUMERS                          |
|  (Gurukul Agent, UniGuru Orchestrator, Mitra Translator, SVACS)    |
+-------------------------------------------------------------------+
                                  │
                                  │ (SDK / REST HTTP API - Port 8008)
                                  ▼
+-------------------------------------------------------------------+
|                 VAANI VOICE PLATFORM SERVICE                      |
|  (Sentinel REST Gateway, SQLite Cache DB, Tiered Native Engine)   |
+-------------------------------------------------------------------+
                                  │
                                  │ (WAV Audio Bytes Stream/Buffer)
                                  ▼
+-------------------------------------------------------------------+
|                      DOWNSTREAM OUTPUTS                           |
|      (Client Audio Drivers, Speakers, User Web UI, Hardware)     |
+-------------------------------------------------------------------+
```

### 2.1 Upstream Systems
- **Gurukul Agent**: Requests speech synthesis for educational audio responses.
- **UniGuru**: Invokes voice generation for real-time conversational tutor interactions.
- **Mitra Translation Pipeline**: Synthesizes translated regional speech.
- **Future Conversational Agents / Robotics**: Invoke standardized audio synthesis.

### 2.2 Downstream Systems
- **Audio Output Buffers**: Client browsers, speaker output devices, wave file stores.

---

## 3. Authority & Execution Rights

### 3.1 Authority Owned
- **Speech Synthesis Inference**: Full control over local execution models (Kokoro, MMS-TTS, Coqui XTTS, pyttsx3).
- **Voice Cache Management**: Exclusive ownership of persistent `tts_cache.db` and audio artifact storage.
- **Voice Profile Registry**: Maintenance of standard voice catalog (`vaani_teacher`, regional tones).

### 3.2 Authority Explicitly NOT Owned
- **Dialogue & Reasoning Logic**: Vaani never makes conversational or decision-making choices; prompt synthesis is supplied strictly by upstream agents.
- **Text Translation & NLU**: Natural language parsing and translation are performed upstream prior to passing text to Vaani.
- **User Authentication / Authorization DB**: Vaani validates service token headers but does not manage user credentials.

---

## 4. Architectural Guarantees
1. **Sovereignty**: Complete local inference execution. Zero third-party cloud API dependencies.
2. **Replayability**: Hash-indexed caching ensures deterministic audio artifact retrieval.
3. **Graceful Fallback**: If GPU resources are unavailable, the runtime falls back seamlessly to ONNX CPU execution (Kokoro) or system voice engines.
