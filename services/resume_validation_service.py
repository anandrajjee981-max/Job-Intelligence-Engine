"""
Re-run the optimized resume through the existing
analysis pipeline to measure ATS improvement.

The optimized resume is first converted back into a
StructuredResume using the OptimizedResumeAdapter,
allowing the existing ResumeMatcher and ATSAnalyzer
to be reused without modification.
"""

from __future__ import annotations

from dataclasses import dataclass

from schemas.optimized_resume_schema import OptimizedResume
from schemas.resume_schema import StructuredJD, StructuredResume

from services.resume_matcher import ResumeMatcher
from services.ats_analyzer import ATSAnalyzer
from services.optimized_resume_adapter import OptimizedResumeAdapter


@dataclass(slots=True)
class ValidationResult:
    """
    Result of validating an optimized resume against
    the original resume.
    """

    original_score: float
    optimized_score: float
    improvement: float

    original_match_score: float
    optimized_match_score: float

    original_ats_report: object
    optimized_ats_report: object


class ResumeValidationService:
    """
    Validates whether the rewritten resume actually
    improves ATS compatibility.

    Existing modules (ResumeMatcher and ATSAnalyzer)
    are reused without modification.
    """

    def __init__(self) -> None:

        self.matcher = ResumeMatcher()

        self.ats = ATSAnalyzer()

        self.adapter = OptimizedResumeAdapter()

    def validate(
        self,
        original: StructuredResume,
        optimized: OptimizedResume,
        jd: StructuredJD,
    ) -> ValidationResult:
        """
        Compare the original resume with the optimized
        resume using the existing matching pipeline.

        Parameters
        ----------
        original:
            Original parsed resume.

        optimized:
            AI rewritten resume.

        jd:
            Target job description.

        Returns
        -------
        ValidationResult
        """

        # ------------------------------------
        # Convert OptimizedResume -> StructuredResume
        # ------------------------------------

        optimized_resume = self.adapter.adapt(
            optimized,
        )

        # ------------------------------------
        # Original Resume Evaluation
        # ------------------------------------

        original_match = self.matcher.match(
            original,
            jd,
        )

        original_ats = self.ats.analyze(
            original,
            jd,
            original_match,
        )

        # ------------------------------------
        # Optimized Resume Evaluation
        # ------------------------------------

        optimized_match = self.matcher.match(
            optimized_resume,
            jd,
        )

        optimized_ats = self.ats.analyze(
            optimized_resume,
            jd,
            optimized_match,
        )

        # ------------------------------------
        # Return Validation Result
        # ------------------------------------

        return ValidationResult(
            original_score=original_ats.overall_score,
            optimized_score=optimized_ats.overall_score,
            improvement=(
                optimized_ats.overall_score
                - original_ats.overall_score
            ),
            original_match_score=original_match.match_score,
            optimized_match_score=optimized_match.match_score,
            original_ats_report=original_ats,
            optimized_ats_report=optimized_ats,
        )