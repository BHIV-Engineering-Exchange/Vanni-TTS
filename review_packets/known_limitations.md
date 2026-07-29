# Review Packet — Known Limitations

This document lists known runtime limitations of **Vaani V1**.

---

## 1. Inference Performance on CPU without CUDA
- On CPU-only hosts without CUDA GPU acceleration, cold neural inference (Kokoro/MMS) takes ~0.5s to ~7s depending on character length.
- **Mitration**: Persistent SQLite caching reduces repeated prompt latency to `< 5ms`.

## 2. Phonemizer Overhead on Windows Hosts
- On Windows systems, invoking system `espeak-ng` process calls for phonemization adds minor startup overhead.
- **Mitigation**: Linux Docker deployment avoids process invocation overhead by linking directly to `libespeak-ng.so`.

## 3. Speech-to-Text (STT) Status
- STT endpoints (`/v1/stt/transcribe`) return HTTP `501 Not Implemented` in V1.
- Full local Whisper model inference will be enabled in V2.
