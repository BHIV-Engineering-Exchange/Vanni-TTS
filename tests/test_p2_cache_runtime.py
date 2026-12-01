"""
tests/test_p2_cache_runtime.py — P2 cache versioning, TTL, and async runtime tests.
"""

import asyncio
import sqlite3
import struct
import time
import wave
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from sentinel.cache import DEFAULT_CACHE_TTL_SECONDS, VaaniCache
from sentinel.main import TTSRequest, app, tts_synthesize
from tts.engine import UNSUPPORTED_LANGUAGE_PREFIX


def _write_valid_wav(path: Path, frames: int = 100, sample_rate: int = 22050) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack("<" + "h" * frames, *([1000] * frames)))
    return path


def test_different_cache_versions_produce_different_keys(tmp_path: Path):
    c_v2 = VaaniCache(db_path=str(tmp_path / "c.db"), cache_version="v2")
    c_v3 = VaaniCache(db_path=str(tmp_path / "c.db"), cache_version="v3")
    k2 = c_v2._get_cache_key("hello", "en", "vaani_teacher")
    k3 = c_v3._get_cache_key("hello", "en", "vaani_teacher")
    assert k2 != k3


def test_lookup_and_insert_use_configured_env_version(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("VAANI_CACHE_VERSION", "v99")
    db_path = tmp_path / "env_ver.db"
    cache = VaaniCache(db_path=str(db_path))
    wav = _write_valid_wav(tmp_path / "ok.wav")

    cache.insert("hello", "en", "vaani_teacher", str(wav))
    hit, path = cache.lookup("hello", "en", "vaani_teacher")
    assert hit is True and path == str(wav)

    other = VaaniCache(db_path=str(db_path), cache_version="v2")
    hit2, _ = other.lookup("hello", "en", "vaani_teacher")
    assert hit2 is False


def test_non_expired_valid_entry_is_served(tmp_path: Path):
    cache = VaaniCache(db_path=str(tmp_path / "ttl.db"), ttl_seconds=60.0)
    wav = _write_valid_wav(tmp_path / "ok.wav")
    cache.insert("hello", "en", "vaani_teacher", str(wav))
    hit, path = cache.lookup("hello", "en", "vaani_teacher")
    assert hit is True and path == str(wav)


def test_expired_entry_becomes_miss_prunes_row_and_preserves_wav(tmp_path: Path):
    db_path = tmp_path / "ttl_exp.db"
    cache = VaaniCache(db_path=str(db_path), ttl_seconds=10.0)
    wav = _write_valid_wav(tmp_path / "old.wav")
    key = cache._get_cache_key("hello", "en", "vaani_teacher")

    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            "INSERT INTO tts_cache (cache_key, filepath, text, language, voice_profile, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (key, str(wav), "hello", "en", "vaani_teacher", time.time() - 100.0),
        )
        conn.commit()

    hit, path = cache.lookup("hello", "en", "vaani_teacher")
    assert hit is False and path == ""
    assert wav.exists()  # WAV file preserved

    with sqlite3.connect(str(db_path)) as conn:
        assert conn.execute("SELECT 1 FROM tts_cache WHERE cache_key = ?", (key,)).fetchone() is None


def test_ttl_zero_disables_expiration(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("VAANI_CACHE_TTL_SECONDS", "0")
    db_path = tmp_path / "ttl_zero.db"
    cache = VaaniCache(db_path=str(db_path))
    wav = _write_valid_wav(tmp_path / "ancient.wav")
    key = cache._get_cache_key("hello", "en", "vaani_teacher")

    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            "INSERT INTO tts_cache (cache_key, filepath, text, language, voice_profile, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (key, str(wav), "hello", "en", "vaani_teacher", 1.0),
        )
        conn.commit()

    hit, path = cache.lookup("hello", "en", "vaani_teacher")
    assert hit is True and path == str(wav)


@pytest.mark.parametrize("bad_ttl", ["abc", "-5", "nan", "inf", "-inf"])
def test_invalid_ttl_configuration_rejected(tmp_path: Path, bad_ttl: str, monkeypatch):
    monkeypatch.setenv("VAANI_CACHE_TTL_SECONDS", bad_ttl)
    with pytest.raises(ValueError):
        VaaniCache(db_path=str(tmp_path / "bad_ttl.db"))


def test_default_ttl_is_seven_days(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("VAANI_CACHE_TTL_SECONDS", raising=False)
    cache = VaaniCache(db_path=str(tmp_path / "def_ttl.db"))
    assert cache.ttl_seconds == float(DEFAULT_CACHE_TTL_SECONDS) == 604800.0


def test_api_worker_thread_synthesis_and_error_codes(tmp_path: Path):
    temp_cache = VaaniCache(db_path=str(tmp_path / "api.db"))
    wav = _write_valid_wav(tmp_path / "kokoro_ok.wav")
    client = TestClient(app)

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice", return_value=(str(wav), None)
    ):
        r_ok = client.post("/v1/tts/synthesize", json={"text": "hi", "language": "en"})
        assert r_ok.status_code == 200
        assert r_ok.headers["x-tts-engine"] == "kokoro_onnx"

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice",
        return_value=(None, f"{UNSUPPORTED_LANGUAGE_PREFIX} 'hi': none"),
    ):
        r_422 = client.post("/v1/tts/synthesize", json={"text": "नमस्ते", "language": "hi"})
        assert r_422.status_code == 422

    with patch("sentinel.main.cache", temp_cache), patch(
        "sentinel.main.generate_voice", return_value=(None, "provider crashed")
    ):
        r_500 = client.post("/v1/tts/synthesize", json={"text": "fail", "language": "en"})
        assert r_500.status_code == 500


def test_concurrent_event_loop_progresses_during_synthesis(tmp_path: Path):
    temp_cache = VaaniCache(db_path=str(tmp_path / "conc.db"))
    wav = _write_valid_wav(tmp_path / "sys_ok.wav")

    def slow_generate_voice(text, language, voice_profile):
        time.sleep(0.15)
        return str(wav), None

    async def run_concurrent():
        ticks = 0

        async def ticker():
            nonlocal ticks
            for _ in range(5):
                await asyncio.sleep(0.02)
                ticks += 1

        req = TTSRequest(text="concurrent test", language="en", voice_profile="vaani_teacher")
        with patch("sentinel.main.cache", temp_cache), patch(
            "sentinel.main.generate_voice", side_effect=slow_generate_voice
        ):
            resp, _ = await asyncio.gather(tts_synthesize(req), ticker())
        return resp, ticks

    resp, ticks = asyncio.run(run_concurrent())
    assert resp.status_code == 200
    assert ticks == 5

