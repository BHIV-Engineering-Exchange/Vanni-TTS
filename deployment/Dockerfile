# ============================================================
# Stage 1: Build Stage (Dependency compilation & wheel building)
# ============================================================
FROM python:3.12-slim AS builder

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    libsndfile1-dev \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Create isolated virtual environment for clean artifact transfer
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Upgrade pip and wheel tooling
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Copy requirement definitions and SDK
WORKDIR /build
COPY tts/requirements.txt /build/tts_requirements.txt
COPY sdk /build/sdk

# Install dependencies into virtual environment
RUN pip install --no-cache-dir -r /build/tts_requirements.txt \
    && pip install --no-cache-dir kokoro-onnx soundfile httpx pyttsx3 \
    && pip install --no-cache-dir /build/sdk

# Prune build caches & unnecessary files from venv
RUN find /opt/venv -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true \
    && find /opt/venv -type f -name "*.pyc" -delete || true

# ============================================================
# Stage 2: Final Minimal Runtime Stage
# ============================================================
FROM python:3.12-slim AS runner

# Install only essential runtime libraries (no compilers or dev headers)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsndfile1 \
    espeak-ng \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && rm -rf /var/cache/apt/*

# Copy pre-compiled virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy application source code
COPY . /app

# Expose API gateway port
EXPOSE 8016

# Runtime environment settings
ENV HOST=0.0.0.0 \
    PORT=8016 \
    VAANI_API_URL=http://localhost:8016 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    COQUI_TOS_AGREED=1

# Healthcheck configuration
HEALTHCHECK --interval=15s --timeout=5s --retries=3 --start-period=20s \
  CMD curl -f http://localhost:8016/health || exit 1

# Start Sentinel API gateway
CMD ["python", "sentinel/main.py"]
