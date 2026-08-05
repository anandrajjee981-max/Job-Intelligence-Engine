import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from typing import Tuple
from services.outreach.exceptions import EmailResponseParseError

class EmailResponseParser:
    @staticmethod
    def parse(output_text: str) -> Tuple[str, str]:
        """
        Parses the raw AI output text into subject and body.
        Expects format:
        SUBJECT: <subject>
        BODY:
        <body>
        """
        if output_text is None:
            raise EmailResponseParseError("Response is None.")
            
        if not output_text.strip():
            raise EmailResponseParseError("Response is empty or whitespace-only.")
            
        if "SUBJECT:" not in output_text or "BODY:" not in output_text:
            raise EmailResponseParseError("Response is missing SUBJECT: or BODY: markers.")
            
        # Split on the FIRST valid BODY: marker
        parts = output_text.split("BODY:", 1)
        
        subject_part = parts[0].replace("SUBJECT:", "").strip()
        body_part = parts[1].strip()
        
        if not subject_part:
            raise EmailResponseParseError("Parsed subject is empty.")
            
        if not body_part:
            raise EmailResponseParseError("Parsed body is empty.")
            
        return subject_part, body_part
