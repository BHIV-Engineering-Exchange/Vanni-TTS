"""
hias_companion/config.py — Runtime configuration for HIAS Voice Companion.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional


class VoiceCompanionConfig(BaseModel):
    enabled: bool = Field(default=True, description="Master enable/disable toggle")
    voice_profile: str = Field(default="vaani_teacher", description="Voice profile ID")
    language: str = Field(default="en", description="Default ISO language code")
    max_conversation_seconds: int = Field(default=30, description="Max turn-taking duration limit")
    queue_timeout_seconds: int = Field(default=10, description="Inactivity or queue threshold")
    idle_timeout_seconds: int = Field(default=15, description="Idle conversation timeout")
    speaking_volume: float = Field(default=0.8, description="Output volume level (0.0 - 1.0)")
    quiet_hours_enabled: bool = Field(default=False, description="Mute audio during quiet hours")
    
    # Custom Greetings & Announcements
    greeting_templates: Dict[str, str] = Field(
        default={
            "morning": "Good morning {name}! Welcome to HIAS. Access granted.",
            "evening": "Good evening {name}! Welcome to HIAS. Access granted.",
            "general": "Welcome {name}! Access granted.",
            "goodbye": "Goodbye {name}! Have a great day."
        }
    )
    announcements: List[str] = Field(
        default=[
            "Office notice: Annual strategy townhall begins at 4 PM in the Main Auditorium.",
            "Visitor notice: All visitors must check in at reception on the ground floor."
        ]
    )
