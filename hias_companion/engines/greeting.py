"""
hias_companion/engines/greeting.py — Configurable Greeting Engine.
Generates time-aware greetings and event-based welcome messages.
"""

import datetime
from hias_companion.config import VoiceCompanionConfig


class GreetingEngine:
    def __init__(self, config: VoiceCompanionConfig):
        self.config = config

    def generate_greeting(self, user_name: str = "User", event_type: str = "welcome") -> str:
        """Generate greeting message based on time of day and templates."""
        hour = datetime.datetime.now().hour
        
        if event_type == "goodbye":
            template = self.config.greeting_templates.get("goodbye", "Goodbye {name}!")
        elif 5 <= hour < 12:
            template = self.config.greeting_templates.get("morning", "Good morning {name}!")
        elif 17 <= hour < 22:
            template = self.config.greeting_templates.get("evening", "Good evening {name}!")
        else:
            template = self.config.greeting_templates.get("general", "Welcome {name}!")
            
        return template.format(name=user_name)
