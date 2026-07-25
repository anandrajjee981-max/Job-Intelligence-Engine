"""
Converts raw LLM output into OptimizedResume.
"""

from __future__ import annotations

from schemas.optimized_resume_schema import OptimizedResume
from schemas.resume_rewrite_request import ResumeRewriteRequest


class ResumeRewriteValidationError(Exception):
    pass


class ResponseValidator:

    def validate(
        self,
        response: dict,
        request: ResumeRewriteRequest,
    ) -> OptimizedResume:

        try:

            return OptimizedResume(

                candidate_name=request.resume.candidate_name,

                contact_info=request.resume.contact_info,

                summary=response.get(
                    "summary",
                    request.resume.summary,
                ),

                skills=response.get(
                    "skills",
                    request.resume.skills,
                ),

                tools_technologies=response.get(
                    "tools_technologies",
                    request.resume.tools_technologies,
                ),

                experience=response.get(
                    "experience",
                    request.resume.experience,
                ),

                projects=response.get(
                    "projects",
                    request.resume.projects,
                ),

                education=response.get(
                    "education",
                    request.resume.education,
                ),

                certifications=response.get(
                    "certifications",
                    request.resume.certifications,
                ),

                ats_score_before=request.ats_report.overall_score,

                ats_score_after=request.ats_report.overall_score,

                rewritten_sections=response.get(
                    "rewritten_sections",
                    [],
                ),

                optimization_notes=response.get(
                    "optimization_notes",
                    [],
                ),

            )

        except Exception as exc:

            raise ResumeRewriteValidationError(str(exc))