from abc import ABC, abstractmethod
import os
import sys

# Ensure root is visible
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput, GeneratedEmail

class BaseEmailProvider(ABC):
    @abstractmethod
    def generate(self, input_data: OutreachInput, prompt: str) -> GeneratedEmail:
        """
        Send prompt to LLM and return a structured GeneratedEmail object.
        """
        pass
