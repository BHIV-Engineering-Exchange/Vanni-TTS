"""
hias_companion/engines/queue.py — Queue Awareness & Pedestrian Flow Prioritization Engine.
"""

from typing import Tuple
from hias_companion.config import VoiceCompanionConfig


class QueueAwarenessEngine:
    def __init__(self, config: VoiceCompanionConfig):
        self.config = config

    def check_flow_status(self, turn_count: int, duration_seconds: int, queue_detected: bool = False) -> Tuple[bool, str]:
        """
        Evaluate interaction duration and queue status.
        Returns (should_conclude, conclusion_message).
        """
        if queue_detected or duration_seconds >= self.config.queue_timeout_seconds or turn_count >= 2:
            msg = (
                "Please proceed through the turnstile so others behind you may enter. "
                "Have a wonderful day!"
            )
            return True, msg

        return False, ""
