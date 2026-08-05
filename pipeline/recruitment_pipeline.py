"""
Recruitment Pipeline
====================

Master orchestration layer for the AI Recruitment Platform.

Responsibilities
----------------
1. Execute Resume Intelligence.
2. Build the shared PipelineContext.
3. Execute Outreach Intelligence.
4. Return the completed PipelineContext.

This class intentionally contains NO business logic.
Business logic belongs inside the respective services.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from matplotlib.style import context

from core.context_builder import PipelineContextBuilder
from core.pipeline_context import PipelineContext

from pipeline.outreach_pipeline import OutreachPipeline
from pipeline.resume_pipeline import ResumePipeline

from schemas.resume_schema import StructuredJD


class RecruitmentPipeline:
    """
    Master pipeline responsible for orchestrating the
    complete AI Recruitment workflow.
    """

    def __init__(
        self,
        resume_pipeline: ResumePipeline | None = None,
        outreach_service=None,
    ) -> None:

        self.resume_pipeline = resume_pipeline or ResumePipeline()
        self.outreach_service = outreach_service

    def run(
        self,
        *,
        resume_path: str | Path,
        job_description: StructuredJD,
        output_directory: str | Path,
        raw_job=None,
    ) -> PipelineContext:
        """
        Execute the complete recruitment pipeline.

        Returns
        -------
        PipelineContext
        """

        # ---------------------------------------------
        # Resume Intelligence
        # ---------------------------------------------

        resume_result = self.resume_pipeline.run(
            resume_path=resume_path,
            job_description=job_description,
            output_directory=output_directory,
        )

        # ---------------------------------------------
        # Build Shared Context
        # ---------------------------------------------

        context = (
            PipelineContextBuilder()
            .with_job(
                raw_job=raw_job,
                structured_jd=job_description,
            )
            .with_resume(
                structured_resume=resume_result.structured_resume,
                ats_report=resume_result.ats_report,
                optimized_resume=resume_result.optimized_resume,
                rewritten_resume=resume_result.rewritten_resume,
                rendered_resume=resume_result.rendered_resume,
                resume_pdf_path=resume_result.resume_pdf_path,
            )
            
            .with_matching(
                match_result=resume_result.match_result,
            )
            
            .add_metadata(
                pipeline="RecruitmentPipeline",
                version="1.0"
            )
            .build()
        )

        context.add_event(
            "Resume Pipeline",
            "Resume Intelligence completed successfully."
        )

        # ---------------------------------------------
        # Outreach (Optional)
        # ---------------------------------------------

        if self.outreach_pipeline:

           context.add_event(
               "Outreach",
               "Starting Outreach Pipeline"
        )

        outreach_result = self.outreach_pipeline.run(
            context
       )

        context.generated_email = outreach_result

        context.add_event(
            "Outreach",
            "Outreach completed successfully"
       )

        return context