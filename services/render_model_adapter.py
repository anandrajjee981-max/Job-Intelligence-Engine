"""
Converts OptimizedResume into ResumeRenderModel.

The renderer depends ONLY on ResumeRenderModel,
never on OptimizedResume.
"""

from __future__ import annotations

from schemas.optimized_resume_schema import OptimizedResume
from schemas.resume_render_model import (
    ResumeRenderModel,
    RenderExperience,
    RenderProject,
    RenderEducation,
)


class RenderModelAdapter:

    def adapt(
        self,
        resume: OptimizedResume,
    ) -> ResumeRenderModel:

        return ResumeRenderModel(

            candidate_name=resume.candidate_name,

            contact_info=resume.contact_info,

            summary=resume.summary,

            skills=resume.skills,

            tools_technologies=resume.tools_technologies,

            experience=[
                RenderExperience(
                    title=e.title,
                    company=e.company,
                    start_date=e.start_date,
                    end_date=e.end_date,
                    bullets=e.bullets,
                )
                for e in resume.experience
            ],

            projects=[
                RenderProject(
                    title=p.title,
                    description=p.description,
                    technologies=p.technologies,
                )
                for p in resume.projects
            ],

            education=[
                RenderEducation(
                    institution=e.institution,
                    degree=e.degree,
                    start_year=e.start_year,
                    end_year=e.end_year,
                    grade=e.grade,
                )
                for e in resume.education
            ],

            certifications=resume.certifications,
        )