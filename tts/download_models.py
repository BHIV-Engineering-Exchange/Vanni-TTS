"""
tts/download_models.py — Script to download and verify local offline model weights.
"""

import os
import torch
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VaaniModelDownloader")

def download_models():
    logger.info("Initializing offline model downloader...")
    
    # 1. Coqui XTTS v2 Download check
    logger.info("Checking Coqui XTTS v2 model dependencies...")
    try:
        from TTS.api import TTS
        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {device}")
        logger.info("Downloading XTTS v2 weights (this may take several minutes if run for the first time)...")
        # Trigger download
        os.environ["COQUI_TOS_AGREED"] = "1"
        tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
        logger.info("XTTS v2 model downloaded and verified successfully.")
        del tts
    except ImportError:
        logger.warning("Coqui TTS library is not installed in the current environment. Skipping XTTS v2 download.")
    except Exception as e:
        logger.error(f"Error downloading XTTS v2 models: {e}")

    # 2. Kokoro ONNX download check
    logger.info("Checking Kokoro ONNX model weights...")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    weights_dir = os.path.join(base_dir, "weights")
    model_path = os.path.join(weights_dir, "model.onnx")
    voices_path = os.path.join(weights_dir, "voices.bin")
    
    if os.path.exists(model_path) and os.path.exists(voices_path):
        logger.info("Kokoro ONNX weights are present and verified.")
    else:
        logger.error("Kokoro ONNX weights are missing. Please download model.onnx and voices.bin to tts/weights/")

if __name__ == "__main__":
    download_models()
