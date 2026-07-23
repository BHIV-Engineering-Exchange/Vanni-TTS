# Day 5–6 — Canonical Repository Plan: Vaani Phase IV

This plan maps the lifecycle recommendations, migration order, and dependency graph for all Vaani repository structures in the BHIV platform.

---

## 1. Repository Lifecycle Recommendations

To establish one canonical Voice Platform, repositories must be merged, archived, or preserved:

| Codebase Directory / Repo | Recommendation | Technical Action Required |
| :--- | :--- | :--- |
| **Vanni Standalone Repo** | **PRESERVE (Canonical)** | Designated as the core target repository. All future development for Sentinel, TTS, STT, and the client SDK occurs here. |
| **Gurukul `vaani-engine`** | **ARCHIVE** | Deprecate and archive after deleting duplicate clustering scripts. Keep only `start.py` as a redirection gateway helper. |
| **Gurukul `tts_service`** | **ARCHIVE / DELETE** | Completely delete from the Gurukul directory once the SDK integration is verified. |
| **Gurukul `mitra_tts_integration`** | **MERGE / ARCHIVE** | Migrate the translation (Groq) and language detection (`langdetect`) helper classes into the main Gurukul backend services, and update `tts_provider.py` to import `vaani_sdk`. Archive this folder. |
| **UniGuru Backend/Frontend client** | **INTEGRATE** | Update UniGuru components to communicate with the central Sentinel API using the versioned REST endpoints instead of calling external Render URLs. |

---

## 2. Dependency Migration Graph

The migration follows a strict topological order of dependencies to ensure zero runtime interruptions across BHIV products:

```mermaid
graph TD
    V_SDK[1. Package & Distribute voice_sdk] --> V_SENT[2. Deploy standalone Sentinel Gateway]
    V_SENT --> GK_MIG[3. Refactor Gurukul Backend to SDK]
    V_SENT --> UG_MIG[4. Refactor UniGuru to canonical REST]
    V_SENT --> MITRA_MIG[5. Refactor Mitra wrapper to SDK]
    GK_MIG --> GK_PURGE[6. Purge duplicate vaani-engine & tts_service]
    MITRA_MIG --> GK_PURGE
```

### Phase Details

*   **Step 1: Package Voice SDK (`vaani_sdk`)**:
    Ensure [setup.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sdk/setup.py) is updated and build the package. Distribute it as a local/private package.
*   **Step 2: Deploy Standalone Gateway (Sentinel)**:
    Deploy the core Sentinel FastAPI server using Docker containers on Port `8008`. Maintain the [start.py](file:///C:/PC/Office%20Projects/Gurukul/vaani-engine/start.py) orchestrator redirection helper.
*   **Step 3: Refactor Gurukul Backend**:
    Remove legacy API callers in [voice_provider.py](file:///C:/PC/Office%20Projects/Gurukul/backend/app/services/voice_provider.py) and enforce async client calls.
*   **Step 4: Refactor UniGuru Frontend**:
    Modify the UniGuru client fetch urls in [ChatContainer.tsx](file:///C:/PC/Office%20Projects/Gurukul/Uniguru/frontend/src/components/ChatContainer.tsx) to point to the local Sentinel gateway instance on Port `8008`.
*   **Step 5: Refactor Mitra Pipeline**:
    Modify the Mitra [tts_provider.py](file:///C:/PC/Office%20Projects/Gurukul/mitra_tts_integration/tts_provider.py) to replace custom request payload creation with SDK invocations.
*   **Step 6: Purge Duplicate Code**:
    Delete `cluster_engine.py`, `divergence_engine.py`, `truth_classifier.py`, and `verify_determinism.py` from both repositories. Delete legacy `tts_service` directory.
