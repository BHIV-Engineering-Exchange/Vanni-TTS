"""
examples/test_native_engine.py — Direct engine verification script without network dependency.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tts.engine import generate_voice

def main():
    print("Testing Native Sovereign Voice Engine...")
    
    # 1. English synthesis
    print("[1/3] Synthesizing English text...")
    out_en, err_en = generate_voice("Hello, welcome to the Vaani Sovereign Voice Platform V1.", language="en")
    if err_en:
        print(f"FAILED English synthesis: {err_en}")
    else:
        print(f"SUCCESS English: {out_en}")

    # 2. Hindi synthesis
    print("[2/3] Synthesizing Hindi text...")
    out_hi, err_hi = generate_voice("नमस्ते, वाणी प्लेटफॉर्म पर आपका स्वागत है।", language="hi")
    if err_hi:
        print(f"FAILED Hindi synthesis: {err_hi}")
    else:
        print(f"SUCCESS Hindi: {out_hi}")

if __name__ == "__main__":
    main()
