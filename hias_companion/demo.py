"""
hias_companion/demo.py — Demo Execution Script for HIAS Voice Companion Capability.
Demonstrates:
1. Active operating mode (Hardware supported).
2. Dormant operating mode (Hardware missing/unsupported).
3. Audio generation of the system response using Vaani Voice Engine.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from hias_companion.capability import HIASVoiceCompanionCapability
from tts.engine import generate_voice


def run_demo():
    print("=" * 70)
    print("      HIAS VOICE COMPANION CAPABILITY — OPERATIONAL DEMONSTRATION")
    print("=" * 70)

    # ─────────────────────────────────────────────────────────────
    # DEMO 1: Dormant Operating Mode (Hardware Unavailable)
    # ─────────────────────────────────────────────────────────────
    print("\n--- TEST 1: Deployment on Hardware-Constrained Node (No Audio Device) ---")
    dormant_companion = HIASVoiceCompanionCapability(force_hardware_mock=False)
    print(f"Capability State: {dormant_companion.state}")
    print(f"Hardware Status:  {dormant_companion.hardware_status}")
    print("Result: Capability remains DORMANT. Authentication & Access Control run unaffected.\n")

    # ─────────────────────────────────────────────────────────────
    # DEMO 2: Active Operating Mode (Hardware Supported)
    # ─────────────────────────────────────────────────────────────
    print("--- TEST 2: Deployment on Voice-Enabled Smart Kiosk Node ---")
    active_companion = HIASVoiceCompanionCapability(force_hardware_mock=True)
    print(f"Capability State: {active_companion.state}")
    print(f"Hardware Status:  {active_companion.hardware_status}")

    # Simulate HIAS Authentication Event
    print("\n[HIAS Event Trigger] Employee 'Soham' scans access badge...")
    active_companion.event_listener.publish_event("auth.success", {"user_name": "Soham", "badge_id": "EMP-1082"})

    # Simulate Interactive Query & Response
    print("\n[Interactive Query] User asks: 'Where is Meeting Room B?'")
    result = active_companion.handle_user_query(
        user_name="Soham",
        query="Where is Meeting Room B?",
        turn_count=2,
        duration_seconds=12,
        queue_detected=True
    )

    print(f"\nVoice Companion Response:")
    print(f"  Query In-Domain: {result['in_domain']}")
    print(f"  Queue Concluded: {result['concluded']}")
    print(f"  Text Output:    '{result['response']}'")

    # ─────────────────────────────────────────────────────────────
    # DEMO 3: Generate Real Audio Voice Clip via Vaani Engine
    # ─────────────────────────────────────────────────────────────
    print("\n[Vaani Voice Engine] Synthesizing response into offline WAV audio clip...")
    system_speech_text = f"Good morning Soham! Access granted. {result['response']}"
    
    out_path, err = generate_voice(text=system_speech_text, language="en", voice_profile="vaani_teacher")
    
    if err:
        print(f"ERROR generating voice: {err}")
    else:
        demo_wav_target = os.path.join(os.path.dirname(__file__), "hias_voice_companion_demo.wav")
        # Copy to demo target path
        with open(out_path, "rb") as f_in, open(demo_wav_target, "wb") as f_out:
            f_out.write(f_in.read())
            
        print(f"SUCCESS: Voice clip generated and saved to: {demo_wav_target}")
        print(f"Audio File Size: {os.path.getsize(demo_wav_target)} bytes")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    run_demo()
