# Phase 1 — Canonical Repository Structure: Vaani Sovereign Voice Platform V1

```
Vanni/
├── sentinel/                         # REST Gateway & Telemetry Service
│   ├── main.py                       # FastAPI application & REST routing
│   ├── cache.py                      # SQLite voice artifact persistence layer
│   └── sentinel_contract_schema.md    # API contract specification
├── tts/                              # Sovereign Text-to-Speech Engine Layer
│   ├── engine.py                     # Tiered inference dispatcher (XTTS -> Kokoro -> MMS -> pyttsx3)
│   ├── download_models.py            # Local weights fetcher
│   ├── voice_samples/                # Reference speaker WAV files for XTTS cloning
│   ├── weights/                      # Local ONNX / PyTorch weight store
│   └── audio_samples/                # Synthesized audio output cache directory
├── stt/                              # Speech-to-Text Layer (Phase 8 Foundation)
│   ├── __init__.py                   # STT package initializer
│   ├── stt_engine.py                 # Whisper model engine stub [PLANNED / NOT IMPLEMENTED]
│   └── contracts.py                  # STT request/response schemas
├── sdk/                              # Sovereign Python Client SDK
│   ├── setup.py                      # SDK setup installer
│   └── vaani_sdk/                    # Package root
│       ├── __init__.py               # Package exports
│       ├── client.py                 # Synchronous and Asynchronous Vaani clients
│       └── exceptions.py             # Standardized platform exceptions
├── deployment/                       # Container & Infrastructure Configuration
│   ├── Dockerfile                    # Multi-tier container build definition
│   └── docker-compose.yml            # Container orchestration manifest
├── docs/                             # Architecture & Capability Specs
│   ├── architecture.md               # System architectural diagram and boundaries
│   ├── tantra_capability_definition.md # TANTRA fabric alignment documentation
│   └── canonical_voice_contracts.md  # Frozen REST & SDK schemas
├── examples/                         # Product Integration Examples & Tests
│   ├── verify_sentinel.py            # API & health verification script
│   ├── gurukul_integration_example.py# Integration proof for Gurukul
│   ├── uniguru_integration_example.py# Integration proof for UniGuru
│   └── mitra_integration_example.py  # Integration proof for Mitra
└── review_packets/                   # Verification Proofs & Benchmarks
    ├── REVIEW_PACKET.md              # Master review packet index
    ├── entry_points.md               # Gateway and SDK entry point manifest
    ├── execution_flow.md             # End-to-end execution flow diagrams
    ├── changed_files.md              # Summary of refactored/added files
    ├── api_proofs.md                 # API execution verification logs
    ├── runtime_logs.md               # Platform startup and inference logs
    ├── latency_report.md             # Benchmark statistics (CPU/GPU/Cache)
    ├── integration_proofs.md         # Product integration verification logs
    ├── deployment_proofs.md          # Docker and container verification logs
    ├── known_limitations.md          # V1 runtime limitations
    └── future_work.md                # V2 STT and model expansion roadmap
```

---

## Key Design Rules & Boundaries
1. **Zero External Runtime API Dependencies**: All speech synthesis occurs locally via ONNX runtime, PyTorch, or system voice drivers.
2. **Platform Service Boundary**: Vaani executes speech synthesis and audio caching ONLY. Reasoning, LLM prompt generation, and dialogue orchestration belong strictly in upstream product agents (Gurukul, UniGuru, Mitra).
3. **Unified Client Access**: Consumer products connect to Vaani exclusively through `vaani_sdk` or standard REST calls to port `8008`.
