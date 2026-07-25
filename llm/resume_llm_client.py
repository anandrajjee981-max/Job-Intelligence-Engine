"""
Abstract interface for Resume LLMs.

Gemini/OpenAI implementations should inherit this.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class ResumeLLMClient(ABC):

    @abstractmethod
    def generate_json(
        self,
        prompt: str,
    ) -> dict:
        """
        Returns parsed JSON.
        """
        raise NotImplementedError