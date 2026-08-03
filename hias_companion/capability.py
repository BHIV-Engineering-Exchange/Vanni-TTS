"""
hias_companion/capability.py — Plugin Lifecycle Manager for HIAS Voice Companion.
Handles capability registration (ACTIVE vs DORMANT) and voice interaction workflows.
"""

import logging
from typing import Dict, Any, Optional
from hias_companion.config import VoiceCompanionConfig
from hias_companion.hardware import HardwareDetector
from hias_companion.events import HIASEventListener
from hias_companion.engines import (
    GreetingEngine,
    AnnouncementEngine,
    ContextualAssistantEngine,
    QueueAwarenessEngine
)

logger = logging.getLogger("HIASVoiceCompanion")


class HIASVoiceCompanionCapability:
    """
    Main Capability entry point.
    Plug-and-play architecture: Active if hardware detected, Dormant if unsupported.
    """

    def __init__(self, config: Optional[VoiceCompanionConfig] = None, force_hardware_mock: Optional[bool] = None):
        self.config = config or VoiceCompanionConfig()
        self.hardware_detector = HardwareDetector(force_mock=force_hardware_mock)
        self.event_listener = HIASEventListener()
        
        # Capability State
        self.state = "UNINITIALIZED"
        self.hardware_status = {}
        
        # Engines
        self.greeting_engine = GreetingEngine(self.config)
        self.announcement_engine = AnnouncementEngine(self.config)
        self.assistant_engine = ContextualAssistantEngine()
        self.queue_engine = QueueAwarenessEngine(self.config)
        
        # Initialize capability
        self.initialize()

    def initialize(self):
        """Run hardware detection and register capability status."""
        if not self.config.enabled:
            self.state = "DISABLED"
            logger.info("HIAS Voice Companion disabled via configuration.")
            return

        self.hardware_status = self.hardware_detector.detect()
        
        if self.hardware_status.get("voice_supported"):
            self.state = "ACTIVE"
            logger.info("HIAS Voice Companion Capability ACTIVE — Hardware supported.")
            self._register_event_subscriptions()
        else:
            self.state = "DORMANT"
            logger.info("HIAS Voice Companion Capability DORMANT — Compatible hardware missing. Zero resource impact.")

    def _register_event_subscriptions(self):
        """Subscribe to HIAS events."""
        self.event_listener.subscribe("auth.success", self._on_auth_success)
        self.event_listener.subscribe("visitor.checkin", self._on_visitor_checkin)

    def _on_auth_success(self, payload: Dict[str, Any]):
        if self.state != "ACTIVE":
            return
        user_name = payload.get("user_name", "Employee")
        greeting = self.greeting_engine.generate_greeting(user_name=user_name)
        announcement = self.announcement_engine.get_next_announcement()
        logger.info(f"[Voice Companion Output] {greeting} | Notice: {announcement}")

    def _on_visitor_checkin(self, payload: Dict[str, Any]):
        if self.state != "ACTIVE":
            return
        visitor_name = payload.get("visitor_name", "Visitor")
        logger.info(f"[Voice Companion Output] Welcome {visitor_name}! Please check in at reception.")

    def handle_user_query(self, user_name: str, query: str, turn_count: int = 1, duration_seconds: int = 5, queue_detected: bool = False) -> Dict[str, Any]:
        """
        Handle interactive user dialogue.
        """
        if self.state != "ACTIVE":
            return {
                "active": False,
                "response": "",
                "concluded": True,
                "reason": "Capability is DORMANT"
            }

        # Process contextual assistance
        answer, in_domain = self.assistant_engine.process_query(query)
        
        # Evaluate queue awareness
        should_conclude, conclusion_msg = self.queue_engine.check_flow_status(
            turn_count=turn_count,
            duration_seconds=duration_seconds,
            queue_detected=queue_detected
        )
        
        final_response = answer
        if should_conclude:
            final_response = f"{answer} {conclusion_msg}"
            
        return {
            "active": True,
            "user_name": user_name,
            "query": query,
            "response": final_response,
            "in_domain": in_domain,
            "concluded": should_conclude
        }
