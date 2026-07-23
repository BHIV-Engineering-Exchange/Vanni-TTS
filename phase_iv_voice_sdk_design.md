# Day 9 — Voice SDK Design: Vaani Phase IV

This document specifies the unified design for the **Vaani Client SDK**, which abstracts the platform complexity (such as endpoints, authentication, retries, and audio chunking) from all consuming BHIV products.

---

## 1. Unified SDK Architecture

To serve diverse client environments, the Vaani SDK provides two official client library distributions:
1.  **Vaani Python SDK (`vaani-sdk`)**: Used by backend services like Gurukul, Mitra AI, Robotics controls, and NICAI.
2.  **Vaani JavaScript/TypeScript SDK (`@bhiv/vaani-sdk`)**: Used by web/mobile frontends like UniGuru, Samruddhi, UCCIS, and SVACS.

```
                  ┌──────────────────────────────────────────────┐
                  │                 Consumer App                 │
                  └──────┬───────────────────────────────┬───────┘
                         │                               │
         Python Clients  ▼                               ▼ JS/TS Clients
                  ┌──────────────┐               ┌───────────────┐
                  │  vaani-sdk   │               │ @bhiv/sdk-js  │
                  └──────┬───────┘               └───────┬───────┘
                         │                               │
                         └───────────────┬───────────────┘
                                         │ Common SDK Functions
                                         ▼
                  ┌──────────────────────────────────────────────┐
                  │  * Connection Pool Management (HTTP/2)       │
                  │  * Auto-Retry with Exponential Backoff       │
                  │  * Dynamic Authorization Header Injections   │
                  │  * W3C Trace Parent Propagation              │
                  │  * Stream Chunk Assembly & Buffering         │
                  └──────────────────────────────────────────────┘
```

---

## 2. Python SDK Spec (`vaani-sdk`)

Exposes synchronous and asynchronous classes.

```python
from typing import Optional, Generator, AsyncGenerator
import httpx

class VaaniAsyncClient:
    def __init__(self, base_url: str, api_key: Optional[str] = None, client_secret: Optional[str] = None, timeout: float = 20.0):
        self.client = httpx.AsyncClient(base_url=base_url, timeout=timeout)
        self.api_key = api_key
        self.client_secret = client_secret
        self.token: Optional[str] = None

    async def _get_auth_header(self) -> dict:
        if self.api_key:
            return {"Authorization": f"Bearer {self.api_key}"}
        # Fetch JWT token dynamically via /v1/auth/login if client_secret provided...
        ...

    async def synthesize(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> bytes:
        """
        Retrieves complete WAV audio bytes synchronously from /v1/tts/synthesize.
        """
        ...

    async def synthesize_stream(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> AsyncGenerator[bytes, None]:
        """
        Yields raw speech bytes chunks as they arrive from /v1/tts/stream (chunked transfer).
        """
        ...

    async def transcribe(self, audio_bytes: bytes, language_hint: Optional[str] = None) -> dict:
        """
        Sends multipart audio to /v1/stt/transcribe and returns structured transcription JSON.
        """
        ...
```

---

## 3. JavaScript / TypeScript SDK Spec (`@bhiv/vaani-sdk`)

Exposes a class to be imported in JS frameworks (React, React Native, Node.js):

```typescript
export interface VaaniConfig {
  baseUrl: string;
  apiKey?: string;
  clientSecret?: string;
  timeoutMs?: number;
}

export class VaaniClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(config: VaaniConfig) {
    this.baseUrl = config.baseUrl;
  }

  async synthesize(text: string, language = 'en', voiceProfile = 'vaani_teacher'): Promise<ArrayBuffer> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseUrl}/v1/tts/synthesize`, {
      method: 'POST',
      headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language, voice_profile: voiceProfile })
    });
    return response.arrayBuffer();
  }

  async synthesizeStream(text: string, onChunk: (chunk: Uint8Array) => void, language = 'en', voiceProfile = 'vaani_teacher'): Promise<void> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseUrl}/v1/tts/stream`, {
      method: 'POST',
      headers: { ...headers, 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, language, voice_profile: voiceProfile })
    });
    const reader = response.body?.getReader();
    ...
  }
}
```

---

## 4. Key Cross-Cutting Concerns Handled by SDK
1.  **Exponential Backoff Retry**: When request fails with 5xx or connection error, retries exactly 3 times, waiting `1s`, `2s`, and `4s` between attempts.
2.  **OpenTelemetry Tracing Propagation**: Auto-generates a W3C `traceparent` header if none is present in context, and forwards it to Sentinel to ensure end-to-end request visibility.
3.  **Authentication Handshake**: Automatically refreshes token sessions dynamically for web frontends, preventing client session expirations.
