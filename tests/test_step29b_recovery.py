"""
tests/test_step29b_recovery.py — Step 29B truthful health, 503/422/500, and pyttsx3 recovery tests.
"""

import struct
import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from sentinel.cache import VaaniCache
from sentinel.main import app
from tts.engine import NO_ENGINE_PREFIX, UNSUPPORTED_LANGUAGE_PREFIX


def _write_valid_wav(path: Path, frames: int = 100, sample_rate: int = 22050) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<" + "h" * frames, *([1000] * frames)))
    return path


def test_health_reports_degraded_when_no_engine_available():
    mock_eng = MagicMock()
    mock_eng.xtts_model = None
    mock_eng.kokoro = None
    mock_eng.get_available_languages.return_value = []

    client = TestClient(app)
    with patch("sentinel.main.get_engine", return_value=mock_eng), patch(
        "sentinel.main.PYTTSX3_AVAILABLE", False
    ):
        resp = client.get("/health")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "degraded"
    assert data["operational"] is False
    assert data["available_languages"] == []
    assert data["engines"]["pyttsx3"] is False


def test_health_reports_healthy_when_pyttsx3_operational():
    mock_eng = MagicMock()
    mock_eng.xtts_model = None
    mock_eng.kokoro = None
    mock_eng.get_available_languages.return_value = ["en"]

    client = TestClient(app)
    with patch("sentinel.main.get_engine", return_value=mock_eng), patch(
        "sentinel.main.PYTTSX3_AVAILABLE", True
    ):
        resp = client.get("/health")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert data["operational"] is True
    assert data["available_languages"] == ["en"]
    assert data["engines"]["pyttsx3"] is True


def test_synthesize_returns_503_when_no_engine_available(tmp_path: Path):
    temp_cache = VaaniCache(db_path=str(tmp_path / "c.db"))
    client = TestClient(app)

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice", return_value=(None, f"{NO_ENGINE_PREFIX}.")
    ):
        resp = client.post("/v1/tts/synthesize", json={"text": "hello", "language": "en"})

    assert resp.status_code == 503


def test_synthesize_returns_422_for_unsupported_language(tmp_path: Path):
    temp_cache = VaaniCache(db_path=str(tmp_path / "c.db"))
    client = TestClient(app)

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice",
        return_value=(None, f"{UNSUPPORTED_LANGUAGE_PREFIX} 'xx': none"),
    ):
        resp = client.post("/v1/tts/synthesize", json={"text": "hello", "language": "xx"})

    assert resp.status_code == 422


def test_synthesize_returns_200_and_caches_valid_wav(tmp_path: Path):
    temp_cache = VaaniCache(db_path=str(tmp_path / "c.db"))
    wav = _write_valid_wav(tmp_path / "sys_ok.wav")
    client = TestClient(app)

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice", return_value=(str(wav), None)
    ):
        r1 = client.post("/v1/tts/synthesize", json={"text": "hello", "language": "en"})
        assert r1.status_code == 200
        assert r1.headers["x-tts-engine"] == "pyttsx3"

        r2 = client.post("/v1/tts/synthesize", json={"text": "hello", "language": "en"})
        assert r2.status_code == 200
        assert r2.headers["x-tts-engine"] == "cache"

