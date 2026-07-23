# Day 1 — Repository Inventory: Vaani Sovereign Voice Platform

This inventory identifies and catalogues all active directories, code locations, and components related to the **Vaani Sovereign Voice Platform** across the standalone workspace and the sibling Gurukul system.

---

## 1. Standalone Sovereign Voice Platform Repository (Vanni)
*   **Path**: [c:/Users/soham/OneDrive/Desktop/Vanni](file:///c:/Users/soham/OneDrive/Desktop/Vanni)
*   **Current State**: **Active (Primary)**
*   **Primary Capability**: Core Sovereign Text-to-Speech API gateway, caching, inference execution, client SDK distribution, and Dockerized deployment configurations.
*   **Last Known Activity**: July 2026 (Active development)

### Component Breakdown
| Directory / Component | Purpose | Primary Files | Last Activity | State |
| :--- | :--- | :--- | :--- | :--- |
| **Sentinel Gateway** | FastAPI REST Gateway managing security, metrics, health checks, caching logic, and telemetry. | [sentinel/main.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py)<br>[sentinel/cache.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/cache.py) | July 2026 | Active |
| **Tiered TTS Engine** | Loader/executor for Coqui XTTS v2, Kokoro ONNX, MMS-TTS VITS models, and pyttsx3 fallback. | [tts/engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/tts/engine.py)<br>[tts/download_models.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/tts/download_models.py) | July 2026 | Active |
| **Python client SDK** | Python library distributed to consumer apps for synchronous/asynchronous API requests. | [sdk/vaani_sdk/client.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/vaani_sdk/client.py)<br>[sdk/setup.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/setup.py) | July 2026 | Active |
| **Deployment** | Docker containers mapping runtime dependencies, volume mappings, and environment variables. | [deployment/Dockerfile](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/Dockerfile)<br>[deployment/docker-compose.yml](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/docker-compose.yml) | July 2026 | Active |
| **Examples & Docs** | Integration testing scripts and system architecture evaluations. | [docs/architecture.md](file:///c:/Users/soham/OneDrive/Desktop/Vanni/docs/architecture.md)<br>[examples/verify_sentinel.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/examples/verify_sentinel.py) | July 2026 | Active |
| **Governance Duplicate** | Extraneous narrative divergence detection scripts copy-pasted in sentinel gateway folder. | [sentinel/cluster_engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/cluster_engine.py)<br>[sentinel/divergence_engine.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/divergence_engine.py) | July 2026 | Duplicate / Extraneous |

---

## 2. Gurukul Voice Integration Directories (Gurukul)
*   **Path**: [C:/PC/Office Projects/Gurukul](file:///C:/PC/Office%20Projects/Gurukul)
*   **Current State**: **Active (Consumer / Client Integrations)**
*   **Primary Capability**: Invoking voice generation inside educational/translation pipelines and providing compatibility fallbacks.
*   **Last Known Activity**: June 2026

### Component Breakdown
| Directory / Component | Purpose | Primary Files | Last Activity | State |
| :--- | :--- | :--- | :--- | :--- |
| **Gurukul Backend Client** | Connects Gurukul main endpoints to Vaani V1 Sentinel REST service using the client SDK. | [backend/app/services/voice_provider.py](file:///C:/PC/Office%20Projects/Gurukul/backend/app/services/voice_provider.py) | Mid 2026 | Active |
| **Mitra Translation** | Handles translation and language detection pipelines prior to voice synthesis. | [mitra_tts_integration/translator.py](file:///C:/PC/Office%20Projects/Gurukul/mitra_tts_integration/translator.py)<br>[mitra_tts_integration/language_detector.py](file:///C:/PC/Office%20Projects/Gurukul/mitra_tts_integration/language_detector.py) | Mid 2026 | Active |
| **Vaani Redirect Engine** | Old API service folder, now runs a redirection orchestrator launching the standalone Sentinel. | [vaani-engine/start.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/start.py)<br>[vaani-engine/voice_service_api.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/voice_service_api.py) | Jan 2026 | Redirection Mode / Obsolete |
| **TTS Service Testing** | Older test directory containing basic requirements and local fallback scripts. | [tts_service/test_tiered_tts.py](file:///C:/PC/Office%20Projects/Gurukul/tts_service/test_tiered_tts.py) | Late 2025 | Obsolete |
