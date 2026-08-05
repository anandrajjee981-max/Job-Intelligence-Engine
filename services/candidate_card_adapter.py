"""
Candidate Card Adapter
======================

Converts a StructuredResume into the CandidateCard
required by the Outreach module.

This adapter prevents tight coupling between the
Resume Intelligence and Outreach modules.
"""

from __future__ import annotations

from schemas.resume_schema import StructuredResume
from schemas.candidate_profile import CandidateCard


class CandidateCardAdapter:
    """
    Converts StructuredResume → CandidateCard.
    """

    def adapt(
        self,
        resume: StructuredResume,
    ) -> CandidateCard:

        # Extract strengths from summary if available
        strengths = []

        if resume.summary:
            strengths.append(resume.summary)

        # Add project names as strengths until we have five
        for project in resume.projects:
            if len(strengths) >= 5:
                break

            if isinstance(project, str):
                strengths.append(project)
            else:
                strengths.append(project.title)

        # Fill remaining slots with skills
        for skill in resume.skills:
            if len(strengths) >= 5:
                break

            strengths.append(
                f"Experienced in {skill}"
            )

        # CandidateCard requires exactly five strengths
        while len(strengths) < 5:
            strengths.append("Strong technical background")

        return CandidateCard(

            name=resume.candidate_name or "Candidate",

            skills=resume.skills,

            projects=[
                p if isinstance(p, str) else p.title
                for p in resume.projects
            ],

            strengths=strengths[:5],
        )