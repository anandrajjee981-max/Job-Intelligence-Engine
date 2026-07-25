"""
Resume Rewrite Orchestrator.
"""
from __future__ import annotations
import traceback

from llm.resume_prompt_builder import ResumePromptBuilder
from llm.resume_llm_client import ResumeLLMClient
from llm.response_validator import ResponseValidator

from schemas.optimized_resume_schema import OptimizedResume
from schemas.resume_rewrite_request import ResumeRewriteRequest
def rewrite(self, request):

    prompt = self.prompt_builder.build(request)

    last_exception = None

    for attempt in range(2):

        try:

            print(f"Rewrite attempt {attempt + 1}")

            response = self.llm.generate_json(prompt)

            print("Gemini response received")

            validated = self.validator.validate(
                response,
                request,
            )

            print("Validation successful")

            return validated

        except Exception as e:

            last_exception = e

            print(f"\nRewrite attempt {attempt+1} failed")

            traceback.print_exc()

    raise RuntimeError(
        f"Resume rewrite failed after retries.\n"
        f"Actual error: {last_exception}"
    )

class ResumeRewriter:

    def __init__(
        self,
        llm_client: ResumeLLMClient,
    ):

        self.prompt_builder = ResumePromptBuilder()

        self.llm = llm_client

        self.validator = ResponseValidator()

    def rewrite(self, request):

        prompt = self.prompt_builder.build(request)

        last_exception = None

        for attempt in range(2):

            try:

                print(f"Rewrite attempt {attempt + 1}")

                response = self.llm.generate_json(prompt)

                print("Gemini response received")

                validated = self.validator.validate(
                    response,
                    request,
                )

                print("Validation successful")

                return validated

            except Exception as e:

                last_exception = e

                print(f"\nRewrite attempt {attempt+1} failed")

                traceback.print_exc()

        raise RuntimeError(
            f"Resume rewrite failed after retries.\n"
            f"Actual error: {last_exception}"
        )