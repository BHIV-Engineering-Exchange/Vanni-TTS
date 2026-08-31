import os
import sys
import time

# Add root folder to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sdk.vaani_sdk import VaaniClient, VaaniError

def main():
    print("Initializing Vaani Client SDK...")
    client = VaaniClient(base_url="http://localhost:8016")
    
    print("\n1. Testing health endpoint...")
    try:
        health = client.check_health()
        print(f"Health status: {health}")
    except Exception as e:
        print(f"Health check failed: {e}")
        return
        
    print("\n2. Testing get_voices...")
    try:
        voices = client.get_voices()
        print(f"Available voices: {voices}")
    except Exception as e:
        print(f"Get voices failed: {e}")
        
    print("\n3. Testing get_languages...")
    try:
        languages = client.get_languages()
        print(f"Supported languages: {languages}")
    except Exception as e:
        print(f"Get languages failed: {e}")

    print("\n4. Testing synthesis...")
    try:
        text = "This is a live API synthesis test using the Vaani client SDK."
        print(f"Synthesizing text: '{text}'")
        start = time.time()
        audio_bytes = client.synthesize(text, language="en")
        duration = time.time() - start
        
        output_path = "examples/live_synthesis_output.wav"
        with open(output_path, "wb") as f:
            f.write(audio_bytes)
            
        print(f"SUCCESS: Audio generated in {duration:.2f}s and saved to {output_path}")
        print(f"File size: {len(audio_bytes)} bytes")
    except Exception as e:
        print(f"Synthesis failed: {e}")

if __name__ == "__main__":
    # Wait a moment for server to bind port
    time.sleep(2)
    main()
