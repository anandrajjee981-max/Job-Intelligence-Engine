from pydantic import BaseModel, Field
from typing import List, Optional, Union

class OutreachInput(BaseModel):
    job_id: Union[str, int]
    job_title: str = Field(min_length=1)
    company_name: str = Field(min_length=1)
    skills: List[str] = Field(default_factory=list)
    recruiter_name: Optional[str] = None
    recruiter_email: Optional[str] = None
    job_description: Optional[str] = None
    application_url: Optional[str] = None
    ats_score: Optional[float] = None
    matched_skills: Optional[List[str]] = None
    candidate_name: Optional[str] = None
    missing_skills: Optional[List[str]] = None
    candidate_strengths: Optional[List[str]] = None
    projects: Optional[List[str]] = None
    resume_summary: Optional[str] = None
    company_requirements: Optional[str] = None
    role_requirements: Optional[str] = None
    resume_pdf_path: Optional[str] = None
    years_of_experience: Optional[int] = None

class GeneratedEmail(BaseModel):
    job_id: Union[str, int]
    provider_used: str
    subject: str = Field(min_length=1)
    body: str = Field(min_length=1)
    to_email: Optional[str] = None
    to_name: Optional[str] = None
    resume_pdf_path: Optional[str] = None
    generated_at: str

class DraftResult(BaseModel):
    job_id: Union[str, int]
    subject: str
    body: str
    recipient: Optional[str] = None
    status: str = "draft"
    generated_at: str
