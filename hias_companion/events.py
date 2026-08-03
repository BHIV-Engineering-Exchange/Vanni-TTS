"""
hias_companion/events.py — Read-only HIAS System Event Listener.
Subscribes to authentication, attendance, and visitor events without modifying access decisions.
"""

import logging
from typing import Dict, Any, Callable, List

logger = logging.getLogger("HIASEventListener")


class HIASEventListener:
    """
    Subscribes to HIAS system events.
    Strict rule: Never alters authentication, attendance, or access control decisions.
    """

    def __init__(self):
        self._subscribers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}

    def subscribe(self, event_type: str, callback: Callable[[Dict[str, Any]], None]):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    def publish_event(self, event_type: str, payload: Dict[str, Any]):
        """Publish event to listeners safely."""
        logger.info(f"[HIAS Event Listener] Event received: {event_type} | User: {payload.get('user_name', 'Unknown')}")
        if event_type in self._subscribers:
            for cb in self._subscribers[event_type]:
                try:
                    cb(payload)
                except Exception as e:
                    logger.error(f"Error handling event {event_type}: {e}")
