# Review Packet — Future Roadmap & V2 Work

This document outlines the roadmap for **Vaani V2** expansion.

---

## 1. Full Speech-to-Text (STT) Whisper Integration
- Activate `stt/stt_engine.py` with `faster-whisper` (ONNX / CUDA).
- Implement audio chunk streaming over WebSockets/gRPC (`/v1/stt/stream`).

## 2. Streaming Audio Synthesis
- Implement HTTP Chunked Transfer Encoding for streaming audio packets (`POST /v1/tts/synthesize?stream=true`).

## 3. Dynamic Voice Profile Fine-Tuning
- Support uploading custom speaker WAV samples to train/fine-tune zero-shot voice embeddings dynamically via the Sentinel API.
