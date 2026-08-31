"""
examples/uniguru_integration_example.py — Proof of UniGuru Product Integration with Vaani V1.
"""

import sys
import os
import asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sdk"))

from vaani_sdk.client import VaaniAsyncClient


async def main():
    print("=" * 60)
    print("      UNIGURU ASYNC VOICE PLATFORM INTEGRATION DEMONSTRATION")
    print("=" * 60)
    
    async_client = VaaniAsyncClient(base_url="http://localhost:8016")
    
    # UniGuru tutoring response in Hindi
    tutoring_prompt = "Namaste! Main aapka vyaktigat shikshak hoon. Aaj hum ganit ke mool siddhant samjhenge."
    print(f"[UniGuru] Requesting async synthesis (Hindi prompt): '{tutoring_prompt}'")
    
    try:
        audio_bytes = await async_client.synthesize(
            text=tutoring_prompt,
            language="hi",
            voice_profile="vaani_teacher"
        )
        output_file = os.path.join(os.path.dirname(__file__), "uniguru_hindi_audio.wav")
        with open(output_file, "wb") as f:
            f.write(audio_bytes)
        print(f"[UniGuru] SUCCESS: Generated audio file saved to {output_file} ({len(audio_bytes)} bytes)")
    except Exception as e:
        print(f"[UniGuru] ERROR synthesizing audio: {e}")

if __name__ == "__main__":
    asyncio.run(main())
