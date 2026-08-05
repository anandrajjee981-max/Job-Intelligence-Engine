import os
import sys
import json

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput, GeneratedEmail
from services.outreach.prompt_builder import PromptBuilder
from services.outreach.providers.gemini_provider import GeminiProvider
from services.outreach.providers.mistral_provider import MistralProvider
from services.outreach.providers.base_provider import BaseEmailProvider
from services.outreach.exceptions import EmailGenerationError
from utils.logger import JobLogger

class EmailGenerator:
    PROVIDERS = {
        "gemini": GeminiProvider,
        "mistral": MistralProvider
    }

    def __init__(self, primary_provider: str = None, fallback_provider: str = None):
        self.logger = JobLogger.get_logger()
        self.prompt_builder = PromptBuilder()
        
        # Load config
        self.config = self._load_config()
        
        # Determine and validate primary provider
        self.primary_provider_name = primary_provider or self.config.get("default_provider", "gemini")
        if self.primary_provider_name not in self.PROVIDERS:
            raise ValueError(f"Unknown primary provider: {self.primary_provider_name}")
            
        # Determine and validate fallback provider
        self.fallback_provider_name = fallback_provider
        if self.fallback_provider_name is not None and self.fallback_provider_name not in self.PROVIDERS:
            raise ValueError(f"Unknown fallback provider: {self.fallback_provider_name}")

        self._providers_cache = {}

    def _load_config(self) -> dict:
        config_path = os.path.join(ROOT_DIR, "config", "outreach_config.json")
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Failed to load outreach config: {e}")
            return {}

    def _get_provider_instance(self, provider_name: str) -> BaseEmailProvider:
        """Lazy initialization of AI providers to avoid unnecessary errors if credentials for unused fallbacks are missing."""
        if provider_name in self._providers_cache:
            return self._providers_cache[provider_name]
            
        provider_config = self.config.get("providers", {}).get(provider_name, {})
        env_key = f"{provider_name.upper()}_API_KEY"
        
        # Dummy key allows testing to pass without loading real env vars
        api_key = os.getenv(env_key, "dummy_key_for_testing")
        
        instance = self.PROVIDERS[provider_name](
            api_key=api_key,
            model=provider_config.get("model"),
            temperature=provider_config.get("temperature", 0.7)
        )
        self._providers_cache[provider_name] = instance
        return instance

    def generate(self, input_data: OutreachInput) -> GeneratedEmail:
        self.logger.info(f"EmailGenerator generation request started for Job ID: {input_data.job_id}")
        
        # Prompt is built exactly once
        prompt = self.prompt_builder.build(input_data)
        
        # PRIMARY ATTEMPT
        self.logger.info(f"Selected primary provider: {self.primary_provider_name}")
        try:
            primary_provider = self._get_provider_instance(self.primary_provider_name)
            result = primary_provider.generate(input_data, prompt)
            self.logger.info(f"Primary provider ({self.primary_provider_name}) success for Job ID: {input_data.job_id}")
            return result
        except Exception as e_primary:
            self.logger.error(f"Primary provider ({self.primary_provider_name}) failure: {str(e_primary)}")
            
            # If no fallback is configured, fail immediately
            if not self.fallback_provider_name:
                self.logger.error(f"Final generation failure for Job ID: {input_data.job_id} (No fallback configured)")
                raise EmailGenerationError(f"Primary provider {self.primary_provider_name} failed and no fallback is configured. Error: {str(e_primary)}") from e_primary
            
            # FALLBACK ATTEMPT
            self.logger.info(f"Fallback attempt using provider: {self.fallback_provider_name}")
            try:
                fallback_provider = self._get_provider_instance(self.fallback_provider_name)
            except Exception as e_init:
                self.logger.error(f"Fallback provider ({self.fallback_provider_name}) initialization failure: {str(e_init)}")
                raise EmailGenerationError(f"Primary provider {self.primary_provider_name} failed and fallback {self.fallback_provider_name} failed to initialize. Error: {str(e_init)}") from e_init
            
            try:
                result = fallback_provider.generate(input_data, prompt)
                self.logger.info(f"Fallback provider ({self.fallback_provider_name}) success for Job ID: {input_data.job_id}")
                return result
            except Exception as e_fallback:
                self.logger.error(f"Fallback provider ({self.fallback_provider_name}) failure: {str(e_fallback)}")
                self.logger.error(f"Final generation failure for Job ID: {input_data.job_id} (Both primary and fallback failed)")
                raise EmailGenerationError(f"Both primary ({self.primary_provider_name}) and fallback ({self.fallback_provider_name}) providers failed. Primary error: {str(e_primary)}. Fallback error: {str(e_fallback)}") from e_fallback
