"""
JD Analysis Adapter
===================

Converts the output of the JD Analyzer into a StructuredJD
used by the Resume Intelligence Engine.
"""

from __future__ import annotations

from schemas.resume_schema import StructuredJD


class JDAnalysisAdapter:
    """
    Converts analyzer output into StructuredJD.
    """

    def adapt(
        self,
        analysis: dict,
    ) -> StructuredJD:

        return StructuredJD(

            job_id=analysis.get("job_id", ""),

            title=analysis.get("title", ""),

            company=analysis.get("company", ""),

            location=analysis.get("location"),

            employment_type=analysis.get("employment_type"),

            salary_range=analysis.get("salary_range"),

            required_skills=analysis.get(
                "required_skills",
                [],
            ),

            preferred_skills=analysis.get(
                "preferred_skills",
                [],
            ),

            tools_technologies=analysis.get(
                "tools_technologies",
                [],
            ),

            certifications=analysis.get(
                "certifications",
                [],
            ),

            min_experience_years=analysis.get(
                "min_experience_years",
            ),

            education_requirements=analysis.get(
                "education_requirements",
                [],
            ),

            responsibilities=analysis.get(
                "responsibilities",
                [],
            ),

            qualifications=analysis.get(
                "qualifications",
                [],
            ),

            raw_text=analysis.get(
                "raw_text",
            ),
        )