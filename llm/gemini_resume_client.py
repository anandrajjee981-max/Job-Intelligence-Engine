"""
Gemini implementation of ResumeLLMClient.
"""

from __future__ import annotations

import json
import os
import re

import google.generativeai as genai

from llm.resume_llm_client import ResumeLLMClient
from dotenv import load_dotenv

load_dotenv()

class GeminiResumeClient(ResumeLLMClient):

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "gemini-2.5-flash",
        temperature: float = 0.2,
    ):

        api_key = api_key or os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not configured.")

        genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel(model)

        self.generation_config = {
            "temperature": temperature,
            "response_mime_type": "application/json",
        }

    def generate_json(
        self,
        prompt: str,
    ) -> dict:

        response = self.model.generate_content(
            prompt,
            generation_config=self.generation_config,
        )

        text = response.text.strip()

        return self._parse_json(text)

    def _parse_json(
        self,
        text: str,
    ) -> dict:

        text = text.strip()

        text = re.sub(
            r"^```json",
            "",
            text,
            flags=re.IGNORECASE,
        )

        text = re.sub(
            r"```$",
            "",
            text,
        )

        text = text.strip()

        return json.loads(text)