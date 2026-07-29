"""
examples/mitra_integration_example.py — Proof of Mitra Pipeline Integration with Vaani V1.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sdk"))

from vaani_sdk.client import VaaniClient


def main():
    print("=" * 60)
    print("      MITRA TRANSLATION PIPELINE VOICE INTEGRATION DEMONSTRATION")
    print("=" * 60)
    
    client = VaaniClient(base_url="http://localhost:8008")
    
    # Mitra translation output prompt
    mitra_prompt = "Mitra multilingual pipeline audio generation test."
    print(f"[Mitra] Synthesizing translated output: '{mitra_prompt}'")
    
    try:
        audio_bytes = client.synthesize(text=mitra_prompt, language="en", voice_profile="vaani_teacher")
        output_file = os.path.join(os.path.dirname(__file__), "mitra_audio_output.wav")
        with open(output_file, "wb") as f:
            f.write(audio_bytes)
        print(f"[Mitra] SUCCESS: Audio output saved to {output_file} ({len(audio_bytes)} bytes)")
    except Exception as e:
        print(f"[Mitra] ERROR synthesizing audio: {e}")

if __name__ == "__main__":
    main()
