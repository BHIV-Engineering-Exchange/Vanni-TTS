# VAANI_TTS_HANDOVER.md — Vaani TTS & Sovereign Voice Platform Handover

**Subsystem**: Vaani Text-to-Speech (TTS), Speech-to-Text (STT), Voice SDK, HIAS Voice Companion  
**Receiving Owners**: Vijay Dhawan + Karan + Harsh  
**Previous Owner**: Soham Kotkar  
**Primary Repository**: [Vanni TTS](file:///c:/PC/Office%20Projects/Vanni%20TTS) (`https://github.com/Soham20030/Vanni-TTS.git`)  
**Active Branch**: `main`  
**Last Verified Date**: 13 August 2026  
**Status**: **CANONICAL / WORKING** (Phase IV Canonical Voice Platform & SDK Verified)  

---

## 1. Executive Summary & Architecture

`Vanni-TTS` is the canonical, sovereign voice platform repository for the BHIV ecosystem. It encapsulates the TTS engine, STT engine, Voice SDK, HIAS Voice Companion, and Phase IV unified voice contract API (`voice_contract_v1.md`).

```text
[Incoming Voice Request / HIAS Event]
                 │
                 ▼
     [Vanni TTS: c:\PC\Office Projects\Vanni TTS]
     ├── tts/             ──► [Text-to-Speech Synthesis Engine]
     ├── stt/             ──► [Speech-to-Text Recognition Engine]
     ├── sdk/             ──► [Unified Voice SDK & Voice Contract v1]
     ├── hias_companion/  ──► [HIAS Companion Integration & Demo Packet]
     └── sentinel/        ──► [Voice Sentinel & Health Monitoring]
```

---

## 2. Key Contributions by Soham Kotkar

| Commit SHA | Commit Message | Files Modified | Description & Purpose |
| :--- | :--- | :--- | :--- |
| `7b5e94b` | `feat(hias): add modular HIAS Voice Companion capability and demo packet` | `hias_companion/`, `hias_companion_demo_packet.md` | Modular HIAS Voice Companion integration and demo execution packet. |
| `0c3c711` | `feat(vaani): full convergence of Vaani V1 Sovereign Voice Platform Service` | `tts/`, `stt/`, `sdk/`, `voice_contract_v1.md` | Complete convergence of Vaani V1 Sovereign Voice Platform Service. |
| `33957a6` | `doc: add deliverables for phase iv convergence sprint` | `phase_iv_*` docs | Added Phase IV platform documentation, repository map, and convergence reports. |
| `c445153` | `feat: bootstrap Vaani V1 sovereign voice platform and sdk` | `canonical_repo_structure.md` | Initial bootstrap of Vaani V1 voice platform architecture and SDK design. |

---

## 3. Key Documentation & Specifications in Repository

- **Canonical Architecture**: [canonical_voice_platform_architecture.md](file:///c:/PC/Office%20Projects/Vanni%20TTS/canonical_voice_platform_architecture.md)
- **Voice Contract v1**: [voice_contract_v1.md](file:///c:/PC/Office%20Projects/Vanni%20TTS/voice_contract_v1.md)
- **Voice SDK Design**: [phase_iv_voice_sdk_design.md](file:///c:/PC/Office%20Projects/Vanni%20TTS/phase_iv_voice_sdk_design.md)
- **HIAS Companion Demo**: [hias_companion_demo_packet.md](file:///c:/PC/Office%20Projects/Vanni%20TTS/hias_companion_demo_packet.md)

---

## 4. Execution & Setup Commands

```bash
cd "c:\PC\Office Projects\Vanni TTS"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python tts/engine.py
```

---

## 5. Ownership Transfer Sign-off

- **Previous Owner**: Soham Kotkar
- **Receiving Owners**: Vijay Dhawan + Karan + Harsh
- **Transfer Status**: **READY** (Canonical repository & Phase IV Voice SDK verified)
