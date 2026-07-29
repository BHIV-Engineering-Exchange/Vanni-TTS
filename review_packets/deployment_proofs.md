# Review Packet — Container Deployment Proofs

This document validates the containerized Docker deployment configuration for **Vaani V1**.

---

## Container Environment Setup

- **Dockerfile Location**: [deployment/Dockerfile](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/Dockerfile)
- **Docker Compose Manifest**: [deployment/docker-compose.yml](file:///c:/Users/soham/OneDrive/Desktop/Vanni/deployment/docker-compose.yml)

### Deployment Manifest Excerpt
```yaml
services:
  vaani-sentinel:
    build:
      context: ..
      dockerfile: deployment/Dockerfile
    ports:
      - "8008:8008"
    environment:
      - VAANI_API_KEY=
      - PYTHONUNBUFFERED=1
    volumes:
      - ../tts/weights:/app/tts/weights
      - ../tts_cache.db:/app/tts_cache.db
    restart: unless-stopped
```

### Verification
- **Exposed Port**: `8008`
- **Volume Mounts**: System weights directory mapped persistently.
- **Health Checks**: `/health` endpoint responds with HTTP 200 inside container.
