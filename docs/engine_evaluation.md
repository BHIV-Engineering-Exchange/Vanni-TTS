# TTS Engine Evaluation and Design Document

This document details the evaluation of offline open-source Text-to-Speech (TTS) engines for **Vaani V1**. The goal is to establish a fully sovereign, self-hosted, and offline voice capability for the BHIV Voice Platform.

---

## Evaluated Engines

### 1. Coqui XTTS v2 (Selected as Primary Engine)
* **Description**: A deep learning model based on the Tortoise TTS architecture, highly optimized for zero-shot voice cloning and multi-lingual generation.
* **Supported Languages**: Multi-lingual (17 languages including English `en`, Hindi `hi`, Arabic `ar`, Spanish `es`, French `fr`, Japanese `ja`).
* **Pros**: 
  - Sub-second cloning using just a 3-10s `reference.wav` sample.
  - High emotional expressiveness and natural prosody.
  - Exposes simple Python APIs.
* **Cons**:
  - Extremely heavy. Requires ~2-4 GB VRAM on GPU.
  - CPU inference is slow (~4-8 seconds for average sentences).
* **Verdict**: **Primary high-fidelity engine**. Essential for multilingual voice matching and voice quality.

### 2. Piper TTS (Selected as CPU-optimized Secondary Fallback)
* **Description**: A fast, local neural text-to-speech system optimized for low-end hardware and CPU-only devices.
* **Supported Languages**: Over 30 languages, including English, Spanish, French, and Hindi.
* **Pros**:
  - Extremely fast (Real-Time Factor < 0.2x on standard CPU).
  - Sub-second latency on CPU (runs under 200ms).
  - Very small binary and memory footprint (~50-100MB RAM).
* **Cons**:
  - Pre-trained voices only. Zero-shot cloning of custom reference waveforms is not supported out-of-the-box.
  - Prosody is slightly flatter compared to XTTS v2.
* **Verdict**: **Secondary lightweight engine**. Perfect fallback to replace Google TTS when CUDA/GPU is absent or under peak load.

### 3. Kokoro-82M (Evaluated)
* **Description**: An ultra-compact neural TTS model (82M parameters) that produces studio-quality output using ONNX runtime.
* **Supported Languages**: English, Spanish, French, Japanese, Italian. No native stable Hindi/Arabic support yet.
* **Pros**:
  - Incredible audio quality and natural pacing.
  - Sub-second CPU latency (~150ms).
  - Pre-installed in the current environment via `kokoro-onnx` and `onnxruntime`.
* **Cons**:
  - Missing native Hindi and Arabic phonemization model weights, which are required for Gurukul's multilingual criteria.
* **Verdict**: **Future Roadmap candidate**. Will be integrated once stable multi-lingual Indian language weights are published.

### 4. pyttsx3 (Rejected)
* **Description**: A wrapper for platform-native TTS systems (SAPI5 on Windows, Espeak on Linux).
* **Pros**:
  - 100% offline, zero installation overhead.
* **Cons**:
  - Robotic, metallic sound with no prosody.
  - Non-standard language behavior across platforms.
* **Verdict**: **Rejected** due to unacceptable user-experience quality.

---

## Comparison Matrix

| Metric / Dimension | Coqui XTTS v2 | Piper TTS | Kokoro-82M | pyttsx3 |
| :--- | :--- | :--- | :--- | :--- |
| **Average Latency (GPU)** | ~0.9s | <0.1s | <0.1s | N/A |
| **Average Latency (CPU)** | ~6.0s - 8.0s | ~0.2s | ~0.15s | <0.05s |
| **Memory Footprint** | ~3.0 GB RAM / VRAM | ~80 MB RAM | ~150 MB RAM | <10 MB RAM |
| **Voice Quality** | Excellent (Expressive) | Good (Clear) | Exceptional | Poor (Robotic) |
| **Voice Cloning** | Yes (Zero-shot) | No (Pre-trained) | No | No |
| **Hindi/Arabic Support** | Yes (Native) | Yes (Pre-trained) | No | Limited / SAPI5 dependent |
| **Execution Dependency** | PyTorch, CUDA (recd) | ONNX / Standalone wrapper | ONNX Runtime | SAPI5 / Espeak |

---

## Architectural Decision

To achieve 100% offline sovereign speech synthesis while keeping response latencies low, Vaani V1 adopts a **Tiered Hybrid Architecture**:

1. **Tier 1 (Primary - Coqui XTTS v2)**: Used when an NVIDIA GPU (CUDA) is present. Provides highly expressive voice output and voice cloning matching the "Vaani Teacher" profile.
2. **Tier 2 (Sovereign Fallback - Piper/Kokoro)**: If CUDA is unavailable or a timeout occurs, the system switches automatically to a CPU-optimized local engine rather than calling Google.
   - For English/supported languages, it runs **Kokoro ONNX**.
   - For Hindi/languages not supported by Kokoro, it runs **Piper TTS** or a lightweight model, returning the audio instantly without network dependencies.
