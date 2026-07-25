"""
Response model returned by ResumeService.

This schema represents the complete output of the
resume intelligence workflow after parsing, matching,
ATS analysis, optimization, AI rewriting,
rendering, and validation.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict

from schemas.resume_schema import (
    StructuredResume,
    StructuredJD,
    MatchResult,
    ATSReport,
    ResumeOptimization,
)

from schemas.optimized_resume_schema import OptimizedResume
from services.resume_validation_service import ValidationResult


class ResumeServiceResult(BaseModel):
    """
    Final result produced by ResumeService.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    # ---------------------------------------------------------
    # Inputs
    # ---------------------------------------------------------

    parsed_resume: StructuredResume

    job_description: StructuredJD

    # ---------------------------------------------------------
    # Analysis
    # ---------------------------------------------------------

    match_result: MatchResult

    ats_report: ATSReport

    optimization: ResumeOptimization

    # ---------------------------------------------------------
    # AI Rewrite
    # ---------------------------------------------------------

    optimized_resume: OptimizedResume

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    validation: ValidationResult

    # ---------------------------------------------------------
    # Generated Files
    # ---------------------------------------------------------

    docx_path: Path

    pdf_path: Path

    html_path: Path