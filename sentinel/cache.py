"""
sentinel/cache.py — Persistent SQLite caching for Vaani V1 Platform.
"""

import os
import math
import wave
import sqlite3
import hashlib
import time
import logging
from typing import Optional

logger = logging.getLogger("VaaniCache")

DEFAULT_CACHE_VERSION = "v2"
DEFAULT_CACHE_TTL_SECONDS = 7 * 24 * 60 * 60  # 7 days


def _parse_ttl_seconds(raw_val) -> float:
    """Parse and validate TTL seconds; 0 disables expiration."""
    if raw_val is None or (isinstance(raw_val, str) and not raw_val.strip()):
        return float(DEFAULT_CACHE_TTL_SECONDS)
    try:
        val = float(raw_val)
    except (TypeError, ValueError) as e:
        raise ValueError(f"Invalid VAANI_CACHE_TTL_SECONDS: {raw_val!r}") from e
    if math.isnan(val) or math.isinf(val) or val < 0:
        raise ValueError(f"Invalid VAANI_CACHE_TTL_SECONDS: {raw_val!r}")
    return val


def _is_valid_wav(filepath: str) -> bool:
    """Verify that filepath is a readable WAV with nonzero frames, sample rate, and data."""
    if not filepath or not os.path.exists(filepath):
        return False
    try:
        with wave.open(filepath, "rb") as wf:
            frames = wf.getnframes()
            sample_rate = wf.getframerate()
            if frames <= 0 or sample_rate <= 0:
                return False
            data = wf.readframes(frames)
            if not data or not any(data):
                return False
        return True
    except (wave.Error, EOFError, OSError):
        return False

class VaaniCache:
    def __init__(
        self,
        db_path: str = "tts_cache.db",
        cache_version: Optional[str] = None,
        ttl_seconds: Optional[float] = None,
    ):
        self.db_path = db_path
        raw_ver = cache_version if cache_version is not None else os.getenv("VAANI_CACHE_VERSION", DEFAULT_CACHE_VERSION)
        self.cache_version = (raw_ver or DEFAULT_CACHE_VERSION).strip() or DEFAULT_CACHE_VERSION
        raw_ttl = ttl_seconds if ttl_seconds is not None else os.getenv("VAANI_CACHE_TTL_SECONDS")
        self.ttl_seconds = _parse_ttl_seconds(raw_ttl)
        self._init_db()

    def _init_db(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS tts_cache (
                        cache_key TEXT PRIMARY KEY,
                        filepath TEXT NOT NULL,
                        text TEXT NOT NULL,
                        language TEXT NOT NULL,
                        voice_profile TEXT NOT NULL,
                        created_at REAL NOT NULL
                    )
                """)
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to initialize SQLite cache database: {e}")

    def _get_cache_key(self, text: str, language: str, voice_profile: str) -> str:
        raw = f"{self.cache_version}:{language}:{voice_profile}:{text}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def lookup(self, text: str, language: str, voice_profile: str) -> tuple[bool, str]:
        """
        Check if synthesis exists in cache.
        Returns (exists, filepath).
        """
        cache_key = self._get_cache_key(text, language, voice_profile)
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT filepath, created_at FROM tts_cache WHERE cache_key = ?",
                    (cache_key,)
                )
                row = cursor.fetchone()
                if row:
                    filepath, created_at = row
                    is_expired = self.ttl_seconds > 0 and (time.time() - created_at) > self.ttl_seconds
                    # Check if not expired, file exists on disk, and is a valid non-empty WAV
                    if not is_expired and os.path.exists(filepath) and _is_valid_wav(filepath):
                        return True, filepath
                    else:
                        # File was expired, deleted, or invalid, prune from database
                        cursor.execute(
                            "DELETE FROM tts_cache WHERE cache_key = ?",
                            (cache_key,)
                        )
                        conn.commit()
        except Exception as e:
            logger.error(f"Cache lookup error: {e}")
            
        return False, ""

    def insert(self, text: str, language: str, voice_profile: str, filepath: str):
        """Insert a newly synthesized record into the cache database."""
        if not _is_valid_wav(filepath):
            logger.warning(f"Skipping cache insert for invalid WAV: {filepath}")
            return
        cache_key = self._get_cache_key(text, language, voice_profile)
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT OR REPLACE INTO tts_cache 
                    (cache_key, filepath, text, language, voice_profile, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (cache_key, filepath, text, language, voice_profile, time.time())
                )
                conn.commit()
        except Exception as e:
            logger.error(f"Cache insertion error: {e}")
