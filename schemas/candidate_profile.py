from pydantic import BaseModel, Field, field_validator
from typing import Optional


class ExtractedJobInfo(BaseModel):
    """LLM extraction output — parsed from Job.description text."""

    skills: list[str] = Field(
        default_factory=list, description="Required/preferred skills mentioned in the JD"
    )
    recruiter_email: Optional[str] = Field(
        default=None, description="Recruiter/HR contact email if mentioned in the text"
    )

    @field_validator("recruiter_email")
    @classmethod
    def validate_email_format(cls, v: Optional[str]) -> Optional[str]:
        if v and "@" not in v:
            return None
        return v

    @field_validator("skills")
    @classmethod
    def clean_skills(cls, v: list[str]) -> list[str]:
        cleaned = {s.strip() for s in v if s and s.strip()}
        return sorted(cleaned)


class MatchResult(BaseModel):
    """Final resume-vs-job match output for one Job.

    Note: the Job class has no unique id field, so `url` doubles as the
    identifier here (job postings should have unique URLs).
    """

    title: str
    company: str
    url: str
    recruiter_email: Optional[str] = None

    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    match_score: float = Field(..., ge=0, le=100, description="Match percentage, 0-100")
    verdict: str = Field(..., description="e.g. 'Strong Fit', 'Partial Fit', 'Not a Fit'")


class CandidateCard(BaseModel):
    """LLM extraction output — parsed from a resume PDF's text.

    This is the 'card' shown per-candidate: name, skills, projects, and
    exactly 5 strength points, generated fresh by Gemini for each resume.
    """

    name: str = Field(..., description="Candidate's full name as it appears on the resume")
    skills: list[str] = Field(
        default_factory=list, description="Technical skills listed/implied on the resume"
    )
    projects: list[str] = Field(
        default_factory=list,
        description="Notable projects, each as a short name or one-line description",
    )
    strengths: list[str] = Field(
        ...,
        min_length=5,
        max_length=5,
        description="Exactly 5 concise strength points inferred from the resume",
    )

    @field_validator("skills", "projects")
    @classmethod
    def clean_list(cls, v: list[str]) -> list[str]:
        return [s.strip() for s in v if s and s.strip()]

    @field_validator("strengths")
    @classmethod
    def clean_strengths(cls, v: list[str]) -> list[str]:
        cleaned = [s.strip() for s in v if s and s.strip()]
        if len(cleaned) != 5:
            raise ValueError(f"Expected exactly 5 strengths, got {len(cleaned)}")
<<<<<<< HEAD
        return cleaned
=======
        return cleaned
>>>>>>> 07af0d3 (feat: complete recruitment pipeline orchestration and resume integration)
