"""
hias_companion/engines/announcement.py — Configurable Announcement Engine.
"""

from typing import List, Optional
from hias_companion.config import VoiceCompanionConfig


class AnnouncementEngine:
    def __init__(self, config: VoiceCompanionConfig):
        self.config = config

    def get_announcements(self) -> List[str]:
        """Fetch active announcements configured in administration."""
        return self.config.announcements

    def get_next_announcement(self) -> Optional[str]:
        """Get the primary active announcement."""
        if self.config.announcements:
            return self.config.announcements[0]
        return None
