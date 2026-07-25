"""
Schema representing an ATS-optimized resume generated
from the Resume Intelligence Engine.

This is the final output after:

Resume Parsing
→ Resume Matching
→ ATS Analysis
→ Resume Optimization
→ Resume Rewriting
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from schemas.resume_schema import ResumeExperienceEntry


class ResumeProject(BaseModel):
    title: str
    description: str
    technologies: list[str] = Field(default_factory=list)


class ResumeEducation(BaseModel):
    institution: str
    degree: str
    start_year: str | None = None
    end_year: str | None = None
    grade: str | None = None


class OptimizedResume(BaseModel):
    """
    ATS-optimized version of a candidate's resume.
    """

    candidate_name: str

    contact_info: dict = Field(default_factory=dict)

    summary: Optional[str] = None

    skills: list[str] = Field(default_factory=list)

    tools_technologies: list[str] = Field(default_factory=list)

    experience: list[ResumeExperienceEntry] = Field(default_factory=list)

    projects: list[ResumeProject] = Field(default_factory=list)

    education: list[ResumeEducation] = Field(default_factory=list)

    certifications: list[str] = Field(default_factory=list)

    ats_score_before: float

    ats_score_after: float

    rewritten_sections: list[str] = Field(default_factory=list)

    optimization_notes: list[str] = Field(default_factory=list)

    generated_at: datetime = Field(default_factory=datetime.utcnow)