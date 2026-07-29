# Review Packet — End-to-End Execution Flow

This document details the architectural execution flow from consumer app request to native offline audio generation and SQLite cache persistence.

---

## Execution Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User/Product as Product Consumer (Gurukul/UniGuru/Mitra)
    participant SDK as vaani_sdk Client
    participant REST as Sentinel REST Gateway (:8008)
    participant Cache as SQLite Cache Manager (tts_cache.db)
    participant Engine as Vaani Native Voice Engine (tts/engine.py)

    User/Product->>SDK: synthesize(text, language="hi", voice_profile="vaani_teacher")
    SDK->>REST: POST /v1/tts/synthesize {text, language, voice_profile}
    REST->>Cache: lookup(text_hash)
    
    alt Cache Hit
        Cache-->>REST: Return cached WAV file path
        REST-->>SDK: 200 OK + WAV audio bytes (Header: X-TTS-Engine: cache)
    else Cache Miss
        REST->>Engine: generate_voice(text, language, voice_profile)
        
        alt Tier 1: Coqui XTTS v2 (CUDA Available)
            Engine->>Engine: Run XTTS neural synthesis
        else Tier 2: Kokoro ONNX (CPU / English/Spanish/French/Japanese)
            Engine->>Engine: Run ONNX runtime synthesis
        else Tier 2.5: MMS VITS (CPU / Hindi/Arabic)
            Engine->>Engine: Run PyTorch VITS synthesis
        else Tier 3: pyttsx3 (Universal System Fallback)
            Engine->>Engine: Run system voice synthesizer
        end
        
        Engine-->>REST: Return synthesized WAV filepath
        REST->>Cache: insert(text_hash, filepath)
        REST-->>SDK: 200 OK + WAV audio bytes (Header: X-TTS-Engine: <tier_used>)
    end

    SDK-->>User/Product: Return raw audio bytes for playback
```
