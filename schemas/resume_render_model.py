"""
Common render model used by all resume renderers.

Any resume source (OptimizedResume, LinkedIn profile,
JSON Resume, etc.) should first be converted into this
model before rendering.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class RenderExperience(BaseModel):
    title: str
    company: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    bullets: list[str] = Field(default_factory=list)


class RenderProject(BaseModel):
    title: str
    description: str
    technologies: list[str] = Field(default_factory=list)


class RenderEducation(BaseModel):
    institution: str
    degree: str
    start_year: str | None = None
    end_year: str | None = None
    grade: str | None = None


class ResumeRenderModel(BaseModel):
    candidate_name: str

    contact_info: dict = Field(default_factory=dict)

    summary: str | None = None

    skills: list[str] = Field(default_factory=list)

    tools_technologies: list[str] = Field(default_factory=list)

    experience: list[RenderExperience] = Field(default_factory=list)

    projects: list[RenderProject] = Field(default_factory=list)

    education: list[RenderEducation] = Field(default_factory=list)

    certifications: list[str] = Field(default_factory=list)