from __future__ import annotations

from core.ai.provider_registry import ProviderRegistry


class LLMManager:

    def __init__(self):

        self.registry = ProviderRegistry()

    def generate(
        self,
        provider: str,
        prompt: str,
        **kwargs,
    ):

        model = self.registry.get(provider)

        return model.generate(
            prompt,
            **kwargs,
        )