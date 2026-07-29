# Review Packet — Entry Points Manifest

This document outlines all operational entry points for the **Vaani V1 Voice Platform Service**.

---

## 1. REST Gateway Service Entry Point

- **Primary Entry File**: [sentinel/main.py](file:///c:/Users/soham/OneDrive/Desktop/Vanni/sentinel/main.py)
- **Framework**: FastAPI / Uvicorn
- **Default Host & Port**: `0.0.0.0:8008`
- **Execution Command**:
  ```bash
  python sentinel/main.py
  ```
  or via Uvicorn CLI:
  ```bash
  uvicorn sentinel.main:app --host 0.0.0.0 --port 8008 --reload
  ```

---

## 2. Python SDK Entry Point

- **Package Name**: `vaani_sdk`
- **Installation Command**:
  ```bash
  pip install -e ./sdk
  ```
- **Primary Exports**:
  - `VaaniClient`: Synchronous client for scripts and synchronous consumer web backends.
  - `VaaniAsyncClient`: Asynchronous client for async frameworks (FastAPI, asyncio event loops).

---

## 3. Containerized Deployment Entry Point

- **Dockerfile**: [deployment/Dockerfile](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/Dockerfile)
- **Docker Compose**: [deployment/docker-compose.yml](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/docker-compose.yml)
- **Execution Command**:
  ```bash
  cd deployment
  docker-compose up -d --build
  ```

---

## 4. Benchmark & Verification Entry Points

- **Latency Benchmark**: `python review_packets/benchmark.py`
- **Gateway Verification**: `python examples/verify_sentinel.py`
- **Gurukul Integration Proof**: `python examples/gurukul_integration_example.py`
- **UniGuru Integration Proof**: `python examples/uniguru_integration_example.py`
- **Mitra Integration Proof**: `python examples/mitra_integration_example.py`
