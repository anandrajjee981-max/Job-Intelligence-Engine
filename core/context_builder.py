from __future__ import annotations

import uuid
from typing import Optional

from core.pipeline_context import PipelineContext


class PipelineContextBuilder:
    """
    Builds a PipelineContext from the outputs of existing modules.

    This acts as the bridge between independent services and the
    unified orchestration pipeline.
    """

    def __init__(self):
        self.context = PipelineContext(
            pipeline_id=str(uuid.uuid4())
        )

    # =====================================================
    # Job Intelligence
    # =====================================================

    def with_job(
        self,
        raw_job=None,
        structured_jd=None
    ):
        self.context.raw_job = raw_job
        self.context.structured_jd = structured_jd
        return self

    # =====================================================
    # Resume Intelligence
    # =====================================================

    def with_resume(
        self,
        raw_resume=None,
        structured_resume=None,
        ats_report=None,
        optimized_resume=None,
        rewritten_resume=None,
        rendered_resume=None,
        resume_pdf_path=None
    ):
        self.context.raw_resume = raw_resume
        self.context.structured_resume = structured_resume
        self.context.ats_report = ats_report
        self.context.optimized_resume = optimized_resume
        self.context.rewritten_resume = rewritten_resume
        self.context.rendered_resume = rendered_resume
        self.context.resume_pdf_path = resume_pdf_path
        return self

    # =====================================================
    # Resume Matching
    # =====================================================

    def with_matching(
        self,
        candidate_card=None,
        match_result=None
    ):
        self.context.candidate_card = candidate_card
        self.context.match_result = match_result
        return self

    # =====================================================
    # Outreach
    # =====================================================

    def with_outreach(
        self,
        outreach_input=None,
        generated_email=None,
        send_result=None
    ):
        self.context.outreach_input = outreach_input
        self.context.generated_email = generated_email
        self.context.send_result = send_result
        return self

    # =====================================================
    # Metadata
    # =====================================================

    def add_metadata(self, **kwargs):
        self.context.metadata.update(kwargs)
        return self

    # =====================================================
    # Final Build
    # =====================================================

    def build(self) -> PipelineContext:
        return self.context