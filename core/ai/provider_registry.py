from __future__ import annotations

from typing import Dict

from core.ai.providers.gemini_provider import GeminiProvider
from core.ai.providers.mistral_provider import MistralProvider


class ProviderRegistry:

    def __init__(self):

        self._providers: Dict[str, object] = {
            "gemini": GeminiProvider(),
            "mistral": MistralProvider(),
        }

    def get(self, name: str):

        if name not in self._providers:
            raise ValueError(
                f"Unknown provider '{name}'"
            )

        return self._providers[name]

    def register(
        self,
        name: str,
        provider,
    ):

        self._providers[name] = provider