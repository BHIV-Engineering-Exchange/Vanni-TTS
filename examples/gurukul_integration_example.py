"""
examples/gurukul_integration_example.py — Proof of Gurukul Product Integration with Vaani V1.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sdk"))

from vaani_sdk.client import VaaniClient


def main():
    print("=" * 60)
    print("      GURUKUL VOICE PLATFORM INTEGRATION DEMONSTRATION")
    print("=" * 60)
    
    # 1. Connect to Vaani Sovereign Gateway
    client = VaaniClient(base_url="http://localhost:8008")
    
    # 2. Check engine health
    health = client.check_health()
    print(f"[Gurukul] Vaani Gateway Status: {health.get('status')}")
    print(f"[Gurukul] Active Device: {health.get('device')}")
    
    # 3. Gurukul synthesizes educational prompt
    educational_prompt = "Welcome back students. Today we will explore quantum mechanics and wave function collapse."
    print(f"[Gurukul] Requesting speech synthesis: '{educational_prompt}'")
    
    try:
        audio_bytes = client.synthesize(text=educational_prompt, language="en", voice_profile="vaani_teacher")
        output_file = os.path.join(os.path.dirname(__file__), "gurukul_audio_output.wav")
        with open(output_file, "wb") as f:
            f.write(audio_bytes)
        print(f"[Gurukul] SUCCESS: Generated audio file saved to {output_file} ({len(audio_bytes)} bytes)")
    except Exception as e:
        print(f"[Gurukul] ERROR synthesizing audio: {e}")

if __name__ == "__main__":
    main()
