# Base image with Python 3.12
FROM python:3.12-slim

# Install system dependencies (e.g. build-essential, libsndfile1 for soundfile library)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements
COPY tts/requirements.txt /app/tts_requirements.txt
COPY sdk/setup.py /app/sdk_setup.py
COPY sdk/vaani_sdk /app/sdk/vaani_sdk

# Install Python requirements
RUN pip install --no-cache-dir -r /app/tts_requirements.txt
RUN pip install --no-cache-dir kokoro-onnx soundfile
RUN pip install --no-cache-dir -e /app

# Copy the entire platform source
COPY . /app

# Expose Sentinel API gateway port
EXPOSE 8008

# Set environment variables
ENV VAANI_API_URL=http://localhost:8008
ENV PYTHONUNBUFFERED=1

# Run FastAPI gateway
CMD ["python", "sentinel/main.py"]
