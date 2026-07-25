"""
Converts ResumeSchema produced by the Resume Parser
into StructuredResume used by the Resume Intelligence Engine.
"""

from __future__ import annotations

from resume.parser.schema import ResumeSchema

from schemas.resume_schema import (
    StructuredResume,
    ResumeExperienceEntry,
)


class ResumeParserAdapter:
    """
    Adapter between the Resume Parser and
    Resume Intelligence Engine.
    """

    def adapt(
        self,
        resume: ResumeSchema,
    ) -> StructuredResume:

        return StructuredResume(

            candidate_name=resume.contact_info.full_name,

            contact_info={
                "email": resume.contact_info.email,
                "phone": resume.contact_info.phone,
                "location": resume.contact_info.location,
                "linkedin": resume.contact_info.linkedin,
                "github": resume.contact_info.github,
                "portfolio": resume.contact_info.portfolio,
            },

            summary=resume.summary,

            skills=resume.skills,

            tools_technologies=[],

            experience=[
                ResumeExperienceEntry(
                    title=exp.job_title or "",
                    company=exp.company,
                    start_date=exp.start_date,
                    end_date=exp.end_date,
                    bullets=exp.bullets,
                )
                for exp in resume.experience
            ],

            projects=[
                project.name
                for project in resume.projects
            ],

            education=[
                f"{edu.degree} - {edu.institution}"
                for edu in resume.education
            ],

            certifications=[
                cert.name
                for cert in resume.certifications
            ],

            total_experience_years=None,

            raw_text="\n".join(
                resume.raw_sections.values()
            ) if resume.raw_sections else None,
        )