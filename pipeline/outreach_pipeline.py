"""
Outreach Pipeline
=================

Thin orchestration layer for the Outreach module.
"""

from __future__ import annotations

from services.outreach.outreach_service import OutreachService

from services.outreach_context_adapter import (
    OutreachContextAdapter,
)


class OutreachPipeline:

    def __init__(

        self,

        service=None,

    ):

        self.service = service or OutreachService()

        self.adapter = OutreachContextAdapter()

    def run(

        self,

        context,

    ):

        payload = self.adapter.adapt(

            context

        )

        return self.service.process_outreach(

            match_results=[

                payload["match_result"]

            ],

            candidate_card=payload["candidate_card"],

            resume_pdf_path=payload["resume_pdf_path"],

        )