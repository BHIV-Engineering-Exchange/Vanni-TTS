import os
import sys

# Add root folder to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sdk.vaani_sdk import VaaniClient

def generate_samples():
    print("Initializing Vaani Client SDK...")
    client = VaaniClient(base_url="http://localhost:8008")
    
    samples = [
        ("greeting", "Welcome to the sovereign voice platform of the Blackhole Infiverse. We are now running fully offline.", "en"),
        ("performance", "Vaani V1 provides sub-second local CPU latency and serves repeated requests from the persistent SQLite cache in under one millisecond.", "en"),
        ("hindi_fallback", "नमस्ते, वाणी वी वन प्लेटफार्म में आपका स्वागत है।", "hi")
    ]
    
    os.makedirs("examples", exist_ok=True)
    
    for name, text, lang in samples:
        print(f"Generating sample '{name}' ({lang})...")
        try:
            audio_bytes = client.synthesize(text, language=lang)
            filename = f"examples/test_output_{name}.wav"
            with open(filename, "wb") as f:
                f.write(audio_bytes)
            print(f"SUCCESS: Saved {filename} ({len(audio_bytes)} bytes)")
        except Exception as e:
            print(f"FAILED to generate '{name}': {e}")

if __name__ == "__main__":
    generate_samples()
