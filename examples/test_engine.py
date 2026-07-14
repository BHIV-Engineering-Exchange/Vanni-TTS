import os
import sys

# Add root directory to sys.path so we can import tts.engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tts.engine import generate_voice

def main():
    print("Testing Vaani V1 Tiered Engine...")
    text = "Hello, this is a test of the Vaani V1 tiered local voice engine."
    
    output_path, error = generate_voice(text, language="en", voice_profile="vaani_teacher")
    
    if error:
        print(f"Synthesis failed with error: {error}")
    else:
        print(f"Synthesis successful! Audio saved to: {output_path}")
        print(f"File exists: {os.path.exists(output_path)}")
        print(f"File size: {os.path.getsize(output_path)} bytes")

if __name__ == "__main__":
    main()
