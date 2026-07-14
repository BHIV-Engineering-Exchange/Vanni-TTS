"""
tts/engine.py — Vaani Sovereign Voice Synthesis Engine

Provides a tiered local inference engine:
  - Tier 1: Coqui XTTS v2 (for high-fidelity voice cloning, requires GPU/CUDA)
  - Tier 2: Kokoro ONNX (for ultra-fast, high-quality English synthesis on CPU)
  - Tier 3: pyttsx3 (for general lightweight offline fallback)
"""

import os
import torch
import uuid
import logging
import soundfile as sf
from typing import Tuple, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VaaniVoiceEngine")

# Try to import Coqui TTS
COQUI_AVAILABLE = False
try:
    from TTS.api import TTS
    COQUI_AVAILABLE = True
except ImportError:
    logger.warning("Coqui TTS library not found. Tier 1 (XTTS v2) is disabled.")

# Try to import kokoro-onnx
KOKORO_AVAILABLE = False
try:
    from kokoro_onnx import Kokoro
    KOKORO_AVAILABLE = True
except ImportError:
    logger.warning("kokoro-onnx library not found. Tier 2 is disabled.")

# Try to import pyttsx3
PYTTSX3_AVAILABLE = False
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    logger.warning("pyttsx3 library not found. Tier 3 is disabled.")

# Try to import transformers for VITS models (Hindi, Arabic fallbacks)
VITS_AVAILABLE = False
try:
    from transformers import VitsModel, AutoTokenizer
    VITS_AVAILABLE = True
except ImportError:
    logger.warning("transformers library not found or incomplete. MMS Tier 2.5 is disabled.")


class VaaniVoiceEngine:
    def __init__(self, xtts_model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2"):
        self.xtts_model_name = xtts_model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.xtts_model = None
        self.kokoro = None
        self.vits_models = {}
        self.vits_tokenizers = {}
        
        # Paths
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.reference_dir = os.path.join(base_dir, "voice_samples")
        self.weights_dir = os.path.join(base_dir, "weights")
        self.output_dir = os.path.join(base_dir, "audio_samples")
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Agreement for Coqui
        os.environ["COQUI_TOS_AGREED"] = "1"
        
        # Initialize engines
        self._init_kokoro()
        self._init_xtts()
        self._init_pyttsx3()

    def _init_xtts(self):
        if not COQUI_AVAILABLE:
            return
        try:
            logger.info(f"Initializing XTTS v2 on {self.device}...")
            # We don't force CUDA if not available, but log status
            self.xtts_model = TTS(self.xtts_model_name).to(self.device)
            logger.info("XTTS v2 loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load XTTS model: {e}")
            self.xtts_model = None

    def _init_kokoro(self):
        if not KOKORO_AVAILABLE:
            return
        model_path = os.path.join(self.weights_dir, "model.onnx")
        voices_path = os.path.join(self.weights_dir, "voices.bin")
        
        if not os.path.exists(model_path) or not os.path.exists(voices_path):
            logger.warning("Kokoro ONNX weights not found under tts/weights/. Tier 2 disabled.")
            return
            
        try:
            logger.info("Initializing Kokoro ONNX...")
            self.kokoro = Kokoro(model_path, voices_path)
            logger.info("Kokoro ONNX initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to load Kokoro ONNX: {e}")
            self.kokoro = None

    def _init_pyttsx3(self):
        global PYTTSX3_AVAILABLE
        if not PYTTSX3_AVAILABLE:
            return
        try:
            logger.info("Initializing pyttsx3 fallback...")
            # Test initialization
            engine = pyttsx3.init()
            del engine
            logger.info("pyttsx3 initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize pyttsx3: {e}")
            PYTTSX3_AVAILABLE = False

    def generate_voice(self, text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> Tuple[Optional[str], Optional[str]]:
        """
        Synthesize voice using the best available offline engine.
        Returns (output_file_path, error_message).
        """
        if not text or not text.strip():
            return None, "Empty text provided"

        lang = language.lower()
        
        # Normalize simple codes to Kokoro structure (e.g. en -> en-us)
        kokoro_lang = "en-us"
        if lang.startswith("en"):
            kokoro_lang = "en-us"
        elif lang.startswith("fr"):
            kokoro_lang = "fr-fr"
        elif lang.startswith("es"):
            kokoro_lang = "es-es"
        elif lang.startswith("ja"):
            kokoro_lang = "ja-jp"

        # ──────────────────────────────────────────────────────────
        # TIER 1: Coqui XTTS v2
        # ──────────────────────────────────────────────────────────
        if self.xtts_model is not None:
            try:
                # Find reference voice sample
                ref_path = os.path.join(self.reference_dir, "reference.wav")
                if not os.path.exists(ref_path):
                    refs = [f for f in os.listdir(self.reference_dir) if f.endswith('.wav')]
                    if refs:
                        ref_path = os.path.join(self.reference_dir, refs[0])
                    else:
                        ref_path = None

                if ref_path is None:
                    logger.warning("XTTS v2 has no reference.wav voice files. Skipping Tier 1.")
                else:
                    filename = f"xtts_{uuid.uuid4()}.wav"
                    output_path = os.path.join(self.output_dir, filename)
                    logger.info(f"[TIER 1] Synthesizing via XTTS v2 | Lang: {lang}")
                    
                    self.xtts_model.tts_to_file(
                        text=text,
                        speaker_wav=ref_path,
                        language=lang,
                        file_path=output_path
                    )
                    return output_path, None
            except Exception as e:
                logger.error(f"Tier 1 (XTTS v2) failed: {e}. Falling back to next tier.")

        # ──────────────────────────────────────────────────────────
        # TIER 2: Kokoro ONNX (English, Spanish, French, Japanese)
        # ──────────────────────────────────────────────────────────
        if self.kokoro is not None and lang in ["en", "es", "fr", "ja", "en-us", "en-gb"]:
            try:
                filename = f"kokoro_{uuid.uuid4()}.wav"
                output_path = os.path.join(self.output_dir, filename)
                logger.info(f"[TIER 2] Synthesizing via Kokoro ONNX | Lang: {kokoro_lang}")
                
                # Use a suitable voice (e.g. af_bella for female teacher, or voice matching profile)
                voice_name = "af_bella"
                if voice_profile == "vaani_teacher":
                    voice_name = "af_bella"
                
                samples, sample_rate = self.kokoro.create(
                    text=text,
                    voice=voice_name,
                    speed=1.0,
                    lang=kokoro_lang
                )
                sf.write(output_path, samples, sample_rate)
                return output_path, None
            except Exception as e:
                logger.error(f"Tier 2 (Kokoro ONNX) failed: {e}. Falling back to pyttsx3.")

        # ──────────────────────────────────────────────────────────
        # TIER 2.5: MMS-TTS VITS models (Hindi, Arabic, etc. Offline)
        # ──────────────────────────────────────────────────────────
        if VITS_AVAILABLE and lang in ["hi", "ar", "hin", "ara"]:
            try:
                model_mapping = {
                    "hi": "facebook/mms-tts-hin",
                    "hin": "facebook/mms-tts-hin",
                    "ar": "facebook/mms-tts-ara",
                    "ara": "facebook/mms-tts-ara"
                }
                model_id = model_mapping.get(lang)
                if model_id:
                    filename = f"mms_{uuid.uuid4()}.wav"
                    output_path = os.path.join(self.output_dir, filename)
                    logger.info(f"[TIER 2.5] Synthesizing via MMS-TTS | Model: {model_id} | Lang: {lang}")
                    
                    if lang not in self.vits_models:
                        logger.info(f"Lazy loading MMS-TTS weights for model: {model_id}...")
                        self.vits_models[lang] = VitsModel.from_pretrained(model_id)
                        self.vits_tokenizers[lang] = AutoTokenizer.from_pretrained(model_id)
                        logger.info(f"Model {model_id} loaded successfully.")
                        
                    model = self.vits_models[lang]
                    tokenizer = self.vits_tokenizers[lang]
                    
                    inputs = tokenizer(text, return_tensors="pt")
                    with torch.no_grad():
                        output = model(**inputs).waveform
                        
                    waveform = output.squeeze().cpu().numpy()
                    sample_rate = model.config.sampling_rate
                    sf.write(output_path, waveform, sample_rate)
                    return output_path, None
            except Exception as e:
                logger.error(f"Tier 2.5 (MMS-TTS) failed: {e}. Falling back to next tier.")

        # ──────────────────────────────────────────────────────────
        # TIER 3: pyttsx3 (Standard system offline engine)
        # ──────────────────────────────────────────────────────────
        if PYTTSX3_AVAILABLE:
            try:
                filename = f"sys_{uuid.uuid4()}.wav"
                output_path = os.path.join(self.output_dir, filename)
                logger.info(f"[TIER 3] Synthesizing via pyttsx3 | Lang: {lang}")
                
                # Generate via pyttsx3
                engine = pyttsx3.init()
                
                # Attempt to configure language if supported
                voices = engine.getProperty("voices")
                selected_voice = None
                for voice in voices:
                    if lang in voice.languages or any(lang in l.lower() for l in voice.languages):
                        selected_voice = voice.id
                        break
                if not selected_voice and voices:
                    selected_voice = voices[0].id
                
                if selected_voice:
                    engine.setProperty("voice", selected_voice)
                
                engine.setProperty("rate", 150)  # Moderate speech rate
                engine.save_to_file(text, output_path)
                engine.runAndWait()
                
                # Clean up pyttsx3 engine object
                del engine
                
                if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    return output_path, None
                else:
                    return None, "pyttsx3 generated empty audio file"
            except Exception as e:
                logger.error(f"Tier 3 (pyttsx3) failed: {e}")
                return None, f"All native TTS tiers failed. Final error: {e}"

        return None, "No native offline TTS engines available."


# Singleton instance
_engine = None

def get_engine() -> VaaniVoiceEngine:
    global _engine
    if _engine is None:
        _engine = VaaniVoiceEngine()
    return _engine

def generate_voice(text: str, language: str = "en", voice_profile: str = "vaani_teacher") -> Tuple[Optional[str], Optional[str]]:
    engine = get_engine()
    return engine.generate_voice(text, language, voice_profile)
