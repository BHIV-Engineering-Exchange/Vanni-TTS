"""
sentinel/cache.py — Persistent SQLite caching for Vaani V1 Platform.
"""

import os
import sqlite3
import hashlib
import time
import logging

logger = logging.getLogger("VaaniCache")

class VaaniCache:
    def __init__(self, db_path: str = "tts_cache.db"):
        self.db_path = db_path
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
        raw = f"{language}:{voice_profile}:{text}"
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
                    "SELECT filepath FROM tts_cache WHERE cache_key = ?",
                    (cache_key,)
                )
                row = cursor.fetchone()
                if row:
                    filepath = row[0]
                    # Check if file exists on disk
                    if os.path.exists(filepath):
                        return True, filepath
                    else:
                        # File was deleted from disk, prune from database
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
