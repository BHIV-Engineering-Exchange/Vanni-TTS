"""
tests/test_p1_language.py — P1 language correctness and capability detection tests.
"""

import os
import struct
import wave
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from sentinel.cache import VaaniCache
from sentinel.main import app
from tts.engine import UNSUPPORTED_LANGUAGE_PREFIX, VaaniVoiceEngine, _normalize_lang_code


def _write_valid_wav(path: Path, frames: int = 100, sample_rate: int = 22050) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<" + "h" * frames, *([1000] * frames)))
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
    os.makedirs(eng.reference_dir, exist_ok=True)
    os.makedirs(eng.output_dir, exist_ok=True)
    return eng


class _FakeVoice:
    def __init__(self, vid: str, languages):
        self.id = vid
        self.languages = languages


class _FakePyttsx3:
    def __init__(self, voices):
        self._voices = voices
        self.selected_voice = None
        self.target = None

    def getProperty(self, name):
        return self._voices

    def setProperty(self, name, val):
        if name == "voice":
            self.selected_voice = val

    def save_to_file(self, text, output_path):
        self.target = output_path

    def runAndWait(self):
        _write_valid_wav(Path(self.target))


def test_hindi_with_only_english_voices_returns_unsupported_error(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    fake = _FakePyttsx3([_FakeVoice("david", ["en-US"]), _FakeVoice("zira", ["en-US"])])

    with patch("tts.engine.PYTTSX3_AVAILABLE", True), patch("tts.engine.pyttsx3", create=True) as mock_p3:
        mock_p3.init.return_value = fake
        out, err = eng.generate_voice("नमस्ते", language="hi")

    assert out is None
    assert err is not None
    assert err.startswith(UNSUPPORTED_LANGUAGE_PREFIX)


def test_english_with_en_us_voice_succeeds(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    fake = _FakePyttsx3([_FakeVoice("david", ["en-US"])])

    with patch("tts.engine.PYTTSX3_AVAILABLE", True), patch("tts.engine.pyttsx3", create=True) as mock_p3:
        mock_p3.init.return_value = fake
        out, err = eng.generate_voice("Hello world", language="en")

    assert err is None
    assert out is not None and Path(out).exists()
    assert fake.selected_voice == "david"


def test_unknown_language_xx_rejected_without_fallback(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    fake = _FakePyttsx3([_FakeVoice("david", ["en-US"])])

    with patch("tts.engine.PYTTSX3_AVAILABLE", True), patch("tts.engine.pyttsx3", create=True) as mock_p3:
        mock_p3.init.return_value = fake
        out, err = eng.generate_voice("test", language="xx")

    assert out is None
    assert err.startswith(UNSUPPORTED_LANGUAGE_PREFIX)
    assert fake.selected_voice is None


def test_get_available_languages_reports_en_only_for_english_pyttsx3(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    fake = _FakePyttsx3([_FakeVoice("david", ["en-US"]), _FakeVoice("zira", ["en_GB"])])

    with patch("tts.engine.PYTTSX3_AVAILABLE", True), patch("tts.engine.pyttsx3", create=True) as mock_p3:
        mock_p3.init.return_value = fake
        langs = eng.get_available_languages()

    assert langs == ["en"]


def test_regional_language_normalization_and_deduplication():
    assert _normalize_lang_code("en-US") == "en"
    assert _normalize_lang_code("en_GB") == "en"
    assert _normalize_lang_code("HI-in") == "hi"
    assert _normalize_lang_code("") == ""


def test_api_languages_reflects_runtime_availability(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    fake = _FakePyttsx3([_FakeVoice("david", ["en-US"])])
    client = TestClient(app)

    with patch("sentinel.main.get_engine", return_value=eng), patch(
        "tts.engine.PYTTSX3_AVAILABLE", True
    ), patch("tts.engine.pyttsx3", create=True) as mock_p3:
        mock_p3.init.return_value = fake
        resp = client.get("/v1/tts/languages")

    assert resp.status_code == 200
    assert resp.json() == {"languages": ["en"]}


def test_api_hindi_unsupported_returns_422_and_skips_cache(tmp_path: Path):
    temp_cache = VaaniCache(db_path=str(tmp_path / "p1_cache.db"))
    client = TestClient(app)

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice",
        return_value=(None, f"{UNSUPPORTED_LANGUAGE_PREFIX} 'hi': no compatible offline voice available"),
    ):
        resp = client.post(
            "/v1/tts/synthesize",
            json={"text": "नमस्ते", "language": "hi", "voice_profile": "vaani_teacher"},
        )

    assert resp.status_code == 422
    hit, _ = temp_cache.lookup("नमस्ते", "hi", "vaani_teacher")
    assert hit is False


def test_api_genuine_failure_still_returns_500(tmp_path: Path):
    temp_cache = VaaniCache(db_path=str(tmp_path / "p1_cache.db"))
    client = TestClient(app)

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice",
        return_value=(None, "All native TTS tiers failed."),
    ):
        resp = client.post(
            "/v1/tts/synthesize",
            json={"text": "hello", "language": "en", "voice_profile": "vaani_teacher"},
        )

    assert resp.status_code == 500

