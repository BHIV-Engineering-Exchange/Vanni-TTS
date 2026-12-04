"""
tests/test_step31a_silence_and_catalog.py — Step 31A silence rejection and language catalog tests.
"""

import os
import struct
import wave
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from sentinel.cache import VaaniCache, _is_valid_wav
from sentinel.main import app
from tts.engine import UNSUPPORTED_LANGUAGE_PREFIX, VaaniVoiceEngine, _validate_wav


def _write_pcm_wav(path: Path, sample_value: int, frames: int = 100, sample_rate: int = 22050) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<" + "h" * frames, *([sample_value] * frames)))
    return path


def _make_bare_engine(tmp_path: Path) -> VaaniVoiceEngine:
    eng = VaaniVoiceEngine.__new__(VaaniVoiceEngine)
    eng.xtts_model = None
    eng.kokoro = None
    eng.vits_models = {}
    eng.vits_tokenizers = {}
    eng.reference_dir = str(tmp_path / "refs")
    eng.weights_dir = str(tmp_path / "weights")
    eng.output_dir = str(tmp_path / "out")
    os.makedirs(eng.output_dir, exist_ok=True)
    return eng


class _FakeVoice:
    def __init__(self, vid: str, languages):
        self.id = vid
        self.languages = languages


class _FakePyttsx3:
    def __init__(self, voices, sample_value: int = 1000):
        self._voices = voices
        self._sample_value = sample_value
        self.target = None

    def getProperty(self, name):
        return self._voices

    def setProperty(self, name, val):
        pass

    def save_to_file(self, text, output_path):
        self.target = output_path

    def runAndWait(self):
        _write_pcm_wav(Path(self.target), sample_value=self._sample_value)


def test_all_zero_silent_wav_rejected():
    from tempfile import TemporaryDirectory

    with TemporaryDirectory() as td:
        silent = _write_pcm_wav(Path(td) / "silent.wav", sample_value=0, frames=500)
        ok, err = _validate_wav(str(silent))
        assert ok is False
        assert "silent" in err.lower()
        assert _is_valid_wav(str(silent)) is False


def test_low_amplitude_nonzero_wav_accepted(tmp_path: Path):
    quiet = _write_pcm_wav(tmp_path / "quiet.wav", sample_value=1, frames=100)
    ok, err = _validate_wav(str(quiet))
    assert ok is True
    assert err == ""
    assert _is_valid_wav(str(quiet)) is True


def test_silent_provider_output_rejected_and_never_cached(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    fake = _FakePyttsx3([_FakeVoice("en", ["en-US"])], sample_value=0)
    temp_cache = VaaniCache(db_path=str(tmp_path / "c.db"))
    client = TestClient(app)

    with patch("tts.engine.PYTTSX3_AVAILABLE", True), patch(
        "tts.engine.pyttsx3", create=True
    ) as mock_p3:
        mock_p3.init.return_value = fake
        out, err = eng.generate_voice("hello", language="en")

    assert out is None
    assert "silent" in err.lower()

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice", return_value=(None, err)
    ):
        resp = client.post("/v1/tts/synthesize", json={"text": "hello", "language": "en"})
    assert resp.status_code == 500
    hit, _ = temp_cache.lookup("hello", "en", "vaani_teacher")
    assert hit is False


def test_pyttsx3_does_not_advertise_raw_espeak_hindi_or_other_unverified_langs(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    fake = _FakePyttsx3(
        [
            _FakeVoice("hi", ["hi"]),
            _FakeVoice("fr", ["fr"]),
            _FakeVoice("en", ["en-US"]),
        ]
    )
    client = TestClient(app)

    with patch("sentinel.main.get_engine", return_value=eng), patch(
        "tts.engine.PYTTSX3_AVAILABLE", True
    ), patch("sentinel.main.PYTTSX3_AVAILABLE", True), patch(
        "tts.engine.pyttsx3", create=True
    ) as mock_p3:
        mock_p3.init.return_value = fake
        assert eng.get_available_languages() == ["en"]
        r_langs = client.get("/v1/tts/languages")
        r_health = client.get("/health")
        out_hi, err_hi = eng.generate_voice("नमस्ते", language="hi")

    assert r_langs.status_code == 200
    assert r_langs.json() == {"languages": ["en"]}
    assert r_health.json()["available_languages"] == ["en"]
    assert out_hi is None
    assert err_hi.startswith(UNSUPPORTED_LANGUAGE_PREFIX)

