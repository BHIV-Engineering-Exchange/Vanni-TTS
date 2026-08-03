"""
hias_companion/engines/assistant.py — Domain-Limited Contextual Assistance.
Answers operational access FAQs and rejects out-of-domain conversational queries.
"""

import re
from typing import Tuple


class ContextualAssistantEngine:
    def __init__(self):
        # Operational Access FAQ Knowledge Base
        self.faq_db = {
            r"office timings|working hours|timing": "HIAS office hours are Monday through Friday, 9:00 AM to 6:00 PM.",
            r"visitor|guest": "Visitors must check in at reception on the Ground Floor with a valid government ID.",
            r"meeting room|conference": "Meeting Room A and B are located on the 2nd floor past the main elevators on your right.",
            r"reception|front desk": "The main reception desk is located directly to your left after passing through the main turnstile.",
            r"hostel|accommodation": "Hostel block guidance and access passes are issued at the student services window.",
            r"access|badge|card": "Place your access RFID badge flat against the scanner or look into the facial recognition camera."
        }

    def process_query(self, user_query: str) -> Tuple[str, bool]:
        """
        Process user query.
        Returns (response_text, is_within_domain).
        """
        query_lower = user_query.lower()

        # Check operational FAQ matches
        for pattern, response in self.faq_db.items():
            if re.search(pattern, query_lower):
                return response, True

        # Out of domain query boundary rejection
        fallback_response = (
            "I am specialized in HIAS access assistance. For other topics or detailed support, "
            "please speak with the reception desk."
        )
        return fallback_response, False
