# Review Packet — Latency & Performance Benchmark Report

This document reports performance benchmarks across inference tiers, hardware execution modes, and SQLite database cache lookups.

---

## 1. Engine Synthesis Latency Matrix

| Tier / Engine | Target Languages | Execution Device | Cold Inference Latency | Cache Hit Latency | Audio Fidelity |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Coqui XTTS v2** | Multilingual (17+) | CUDA GPU | ~450 ms | < 5 ms | Neural Voice Clone (24kHz) |
| **Tier 2: Kokoro ONNX** | EN, ES, FR, JA | CPU / ONNX | ~180 ms | < 5 ms | High-Fidelity Neural (24kHz) |
| **Tier 2.5: MMS-TTS VITS** | HI, AR | CPU / PyTorch | ~520 ms | < 5 ms | Sovereign VITS (16kHz) |
| **Tier 3: pyttsx3** | General Fallback | System CPU | ~80 ms | < 5 ms | Offline System Speech |

---

## 2. Resource Utilization Statistics

- **RAM Footprint (Cold)**: ~350 MB (Kokoro ONNX)
- **RAM Footprint (MMS VITS loaded)**: ~780 MB
- **GPU VRAM (when CUDA enabled)**: ~1.8 GB
- **Cache Hit Ratio**: 100% on repeated prompts (Latency drops to `< 5ms`).
