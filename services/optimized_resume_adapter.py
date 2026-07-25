"""
Converts an OptimizedResume back into a StructuredResume.

This allows the existing ResumeMatcher and ATSAnalyzer
to work without any modifications.
"""

from __future__ import annotations

from schemas.optimized_resume_schema import OptimizedResume
from schemas.resume_schema import (
    ResumeExperienceEntry,
    StructuredResume,
)


class OptimizedResumeAdapter:
    """
    Converts an OptimizedResume into a StructuredResume.
    """

    def adapt(
        self,
        optimized: OptimizedResume,
    ) -> StructuredResume:

        experience = []

        for item in optimized.experience:

            experience.append(

                ResumeExperienceEntry(

                    title=item.title,

                    company=item.company,

                    start_date=item.start_date,

                    end_date=item.end_date,

                    bullets=item.bullets,

                )

            )

        education = []

        for edu in optimized.education:

            text = " | ".join(
                part
                for part in [
                    edu.degree,
                    edu.institution,
                    edu.start_year,
                    edu.end_year,
                    edu.grade,
               ]
               if part
            )

            education.append(text)

        certifications = []

        for cert in optimized.certifications:

            if isinstance(cert, str):
                certifications.append(cert)
            else:
                certifications.append(str(cert))

        projects = []

        for project in optimized.projects:
            projects.append(project.title)

        return StructuredResume(

            candidate_name=optimized.candidate_name,

            contact_info=optimized.contact_info,

            summary=optimized.summary,

            skills=optimized.skills,

            tools_technologies=optimized.tools_technologies,

            experience=experience,

            projects=projects,

            education=education,

            certifications=certifications,

            total_experience_years=None,

            raw_text=self._build_raw_text(optimized),

        )

    def _build_raw_text(
        self,
        resume: OptimizedResume,
    ) -> str:

        sections = []

        if resume.summary:
            sections.append(resume.summary)

        sections.extend(resume.skills)

        sections.extend(resume.tools_technologies)

        for exp in resume.experience:

            sections.append(exp.title)

            if exp.company:
                sections.append(exp.company)

            sections.extend(exp.bullets)

        for project in resume.projects:

            sections.append(project.title)

            sections.append(project.description)

            sections.extend(project.technologies)

        for edu in resume.education:

            if edu.degree:
                sections.append(edu.degree)

            if edu.institution:
                sections.append(edu.institution)

            
            if edu.start_year:
                sections.append(edu.start_year)

            if edu.end_year:
                sections.append(edu.end_year)

            if edu.grade:
                sections.append(edu.grade)

        for cert in resume.certifications:
            sections.append(str(cert))

        return "\n".join(
            str(x)
            for x in sections
            if x
        )