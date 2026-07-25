"""
Resume Pipeline
===============

Thin orchestration layer for the Resume Intelligence Engine.

Responsibilities
----------------
1. Receive pipeline inputs
2. Invoke ResumeService
3. Return the final result

Business logic belongs inside ResumeService.
"""

from __future__ import annotations

from pathlib import Path

from schemas.resume_schema import StructuredJD
from schemas.resume_service_result import ResumeServiceResult

from services.resume_service import ResumeService


class ResumePipeline:
    """
    Thin pipeline wrapper around ResumeService.
    """

    def __init__(
        self,
        service: ResumeService | None = None,
    ) -> None:

        self.service = service or ResumeService()

    def run(
        self,
        resume_path: str | Path,
        job_description: StructuredJD,
        output_directory: str | Path,
    ) -> ResumeServiceResult:
        """
        Execute the complete Resume Intelligence pipeline.
        """

        return self.service.process(
            resume_path=resume_path,
            job_description=job_description,
            output_directory=output_directory,
        )