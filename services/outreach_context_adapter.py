"""
Outreach Context Adapter
========================

Converts PipelineContext into the objects required
by OutreachService.
"""

from __future__ import annotations

from core.pipeline_context import PipelineContext

from services.candidate_card_adapter import (
    CandidateCardAdapter,
)


class OutreachContextAdapter:

    def __init__(self):

        self.card_adapter = CandidateCardAdapter()

    def adapt(
        self,
        context: PipelineContext,
    ):

        candidate = self.card_adapter.adapt(

            context.structured_resume

        )

        return {

            "candidate_card": candidate,

            "match_result": context.match_result,

            "resume_pdf_path": context.resume_pdf_path,

        }