"""
Request schema for the Resume Rewriter.

This bundles all artifacts produced by the Resume
Intelligence Engine into a single object for the
rewrite stage.
"""

from __future__ import annotations

from pydantic import BaseModel

from schemas.resume_schema import (
    ATSReport,
    MatchResult,
    ResumeOptimization,
    StructuredJD,
    StructuredResume,
)


class ResumeRewriteRequest(BaseModel):
    """
    Input contract for ResumeRewriter.
    """

    resume: StructuredResume

    jd: StructuredJD

    match_result: MatchResult

    ats_report: ATSReport

    optimization: ResumeOptimization