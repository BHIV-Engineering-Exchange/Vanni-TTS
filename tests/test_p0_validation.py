"""
tests/test_p0_validation.py — P0 WAV validation and cache integrity tests.
"""

import inspect
import os
import sqlite3
import struct
import time
import wave
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from sentinel.cache import VaaniCache, _is_valid_wav
from sentinel.main import app
from tts.engine import VaaniVoiceEngine, _validate_wav, generate_voice


def _write_valid_wav(path: Path, frames: int = 100, sample_rate: int = 22050) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<" + "h" * frames, *([1000] * frames)))
    return path


def _write_empty_wav(path: Path, sample_rate: int = 22050) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"")
    return path


def test_valid_wav_accepted(tmp_path: Path):
    wav_path = _write_valid_wav(tmp_path / "valid.wav")
    ok, err = _validate_wav(str(wav_path))
    assert ok is True
    assert err == ""
    assert _is_valid_wav(str(wav_path)) is True


def test_empty_header_only_wav_rejected(tmp_path: Path):
    wav_path = _write_empty_wav(tmp_path / "empty.wav")
    ok, err = _validate_wav(str(wav_path))
    assert ok is False
    assert "zero audio frames" in err.lower()
    assert _is_valid_wav(str(wav_path)) is False


def test_missing_wav_rejected(tmp_path: Path):
    missing = tmp_path / "does_not_exist.wav"
    ok, err = _validate_wav(str(missing))
    assert ok is False
    assert "does not exist" in err.lower()
    assert _is_valid_wav(str(missing)) is False


def test_malformed_wav_rejected(tmp_path: Path):
    bad_path = tmp_path / "bad.wav"
    bad_path.write_bytes(b"NOT_A_WAV_FILE_1234567890")
    ok, err = _validate_wav(str(bad_path))
    assert ok is False
    assert "unreadable or malformed" in err.lower()
    assert _is_valid_wav(str(bad_path)) is False


def test_cache_insert_and_lookup_valid_wav(tmp_path: Path):
    db_path = tmp_path / "test_cache.db"
    cache = VaaniCache(db_path=str(db_path))
    wav_path = _write_valid_wav(tmp_path / "valid.wav")

    cache.insert("hello", "en", "vaani_teacher", str(wav_path))
    hit, returned_path = cache.lookup("hello", "en", "vaani_teacher")
    assert hit is True
    assert returned_path == str(wav_path)


def test_cache_skips_invalid_wav_insert(tmp_path: Path):
    db_path = tmp_path / "test_cache.db"
    cache = VaaniCache(db_path=str(db_path))
    empty_wav = _write_empty_wav(tmp_path / "empty.wav")

    cache.insert("hello", "en", "vaani_teacher", str(empty_wav))
    hit, returned_path = cache.lookup("hello", "en", "vaani_teacher")
    assert hit is False
    assert returned_path == ""


def test_cache_lookup_prunes_poisoned_entry_and_preserves_file(tmp_path: Path):
    db_path = tmp_path / "test_cache.db"
    cache = VaaniCache(db_path=str(db_path))
    empty_wav = _write_empty_wav(tmp_path / "poisoned.wav")

    key = cache._get_cache_key("namaste", "hi", "vaani_teacher")
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            "INSERT INTO tts_cache (cache_key, filepath, text, language, voice_profile, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (key, str(empty_wav), "namaste", "hi", "vaani_teacher", time.time()),
        )
        conn.commit()

    hit, returned_path = cache.lookup("namaste", "hi", "vaani_teacher")
    assert hit is False
    assert returned_path == ""
    assert empty_wav.exists()  # Underlying audio file remains untouched

    with sqlite3.connect(str(db_path)) as conn:
        row = conn.execute("SELECT 1 FROM tts_cache WHERE cache_key = ?", (key,)).fetchone()
        assert row is None  # Database row was removed


def test_public_signatures_unchanged():
    assert list(inspect.signature(VaaniVoiceEngine.generate_voice).parameters.keys()) == [
        "self", "text", "language", "voice_profile"
    ]
    assert list(inspect.signature(generate_voice).parameters.keys()) == [
        "text", "language", "voice_profile"
    ]
    assert list(inspect.signature(VaaniCache._get_cache_key).parameters.keys()) == [
        "self", "text", "language", "voice_profile"
    ]
    assert list(inspect.signature(VaaniCache.lookup).parameters.keys()) == [
        "self", "text", "language", "voice_profile"
    ]
    assert list(inspect.signature(VaaniCache.insert).parameters.keys()) == [
        "self", "text", "language", "voice_profile", "filepath"
    ]


def test_api_synthesize_does_not_return_200_on_invalid_audio(tmp_path: Path):
    db_path = tmp_path / "api_cache.db"
    temp_cache = VaaniCache(db_path=str(db_path))
    client = TestClient(app)

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice",
        return_value=(None, "Generated WAV has zero audio frames"),
    ):
        resp = client.post(
            "/v1/tts/synthesize",
            json={"text": "test", "language": "hi", "voice_profile": "vaani_teacher"},
        )
    assert resp.status_code == 500
    assert "zero audio frames" in resp.json()["detail"].lower()


def _make_bare_engine(tmp_path: Path) -> VaaniVoiceEngine:
    """Create a VaaniVoiceEngine instance without running real model init."""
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


def test_xtts_provider_valid_and_empty_wav(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)
    (Path(eng.reference_dir) / "reference.wav").write_bytes(b"RIFF")

    class FakeXTTS:
        def __init__(self, write_valid: bool):
            self.write_valid = write_valid

        def tts_to_file(self, text, speaker_wav, language, file_path):
            if self.write_valid:
                _write_valid_wav(Path(file_path))
            else:
                _write_empty_wav(Path(file_path))

    eng.xtts_model = FakeXTTS(write_valid=True)
    out, err = eng.generate_voice("hello", language="en")
    assert err is None and out is not None and Path(out).exists()

    eng.xtts_model = FakeXTTS(write_valid=False)
    out, err = eng.generate_voice("hello", language="en")
    assert out is None and "zero audio frames" in err.lower()
    assert list(Path(eng.output_dir).glob("xtts_*.wav")) == [Path(out)] if out else len(list(Path(eng.output_dir).glob("xtts_*.wav"))) == 1


def test_kokoro_provider_valid_and_empty_wav(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)

    class FakeKokoro:
        def create(self, text, voice, speed, lang):
            return [0.1, 0.2], 22050

    eng.kokoro = FakeKokoro()
    with patch("tts.engine.sf") as mock_sf:
        mock_sf.write.side_effect = lambda p, s, sr: _write_valid_wav(Path(p))
        out, err = eng.generate_voice("hello", language="en")
        assert err is None and out is not None and Path(out).exists()

        mock_sf.write.side_effect = lambda p, s, sr: _write_empty_wav(Path(p))
        out, err = eng.generate_voice("hello", language="en")
        assert out is None and "zero audio frames" in err.lower()
        assert len(list(Path(eng.output_dir).glob("kokoro_*.wav"))) == 1


def test_mms_vits_provider_valid_and_empty_wav(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)

    class FakeTensor:
        def squeeze(self):
            return self
        def cpu(self):
            return self
        def numpy(self):
            return [0.1, 0.2]

    class FakeOutput:
        waveform = FakeTensor()

    class FakeConfig:
        sampling_rate = 16000

    class FakeModel:
        config = FakeConfig()
        def __call__(self, **kwargs):
            return FakeOutput()

    eng.vits_models["hi"] = FakeModel()
    eng.vits_tokenizers["hi"] = lambda text, return_tensors="pt": {"input_ids": [1, 2]}

    with patch("tts.engine.VITS_AVAILABLE", True), patch("tts.engine.sf") as mock_sf:
        mock_sf.write.side_effect = lambda p, s, sr: _write_valid_wav(Path(p))
        out, err = eng.generate_voice("namaste", language="hi")
        assert err is None and out is not None and Path(out).exists()

        mock_sf.write.side_effect = lambda p, s, sr: _write_empty_wav(Path(p))
        out, err = eng.generate_voice("namaste", language="hi")
        assert out is None and "zero audio frames" in err.lower()
        assert len(list(Path(eng.output_dir).glob("mms_*.wav"))) == 1


def test_pyttsx3_provider_valid_and_empty_wav(tmp_path: Path):
    eng = _make_bare_engine(tmp_path)

    class FakeVoice:
        id = "voice_0"
        languages = ["en-US"]

    class FakePyttsx3Engine:
        def __init__(self, write_valid: bool):
            self.write_valid = write_valid
            self.target = None

        def getProperty(self, name):
            return [FakeVoice()]

        def setProperty(self, name, val):
            pass

        def save_to_file(self, text, output_path):
            self.target = output_path

        def runAndWait(self):
            if self.write_valid:
                _write_valid_wav(Path(self.target))
            else:
                _write_empty_wav(Path(self.target))

    with patch("tts.engine.PYTTSX3_AVAILABLE", True), patch("tts.engine.pyttsx3", create=True) as mock_p3:
        mock_p3.init.return_value = FakePyttsx3Engine(write_valid=True)
        out, err = eng.generate_voice("hello", language="en")
        assert err is None and out is not None and Path(out).exists()

        mock_p3.init.return_value = FakePyttsx3Engine(write_valid=False)
        out, err = eng.generate_voice("hello", language="en")
        assert out is None and "zero audio frames" in err.lower()
        assert len(list(Path(eng.output_dir).glob("sys_*.wav"))) == 1

