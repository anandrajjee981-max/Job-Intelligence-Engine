import os
import sys
import pytest
from pydantic import ValidationError

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput
from services.outreach.prompt_builder import PromptBuilder

def test_valid_outreach_input_creation():
    input_data = OutreachInput(
        job_id=1,
        job_title="Software Engineer",
        company_name="Tech Corp"
    )
    assert input_data.job_id == 1
    assert input_data.job_title == "Software Engineer"
    assert input_data.company_name == "Tech Corp"
    assert input_data.skills == []
    assert input_data.recruiter_name is None
    assert input_data.recruiter_email is None
    assert input_data.job_description is None
    assert input_data.application_url is None

def test_invalid_empty_job_title():
    with pytest.raises(ValidationError):
        OutreachInput(job_id=1, job_title="", company_name="Tech Corp")

def test_invalid_empty_company_name():
    with pytest.raises(ValidationError):
        OutreachInput(job_id=1, job_title="Engineer", company_name="")

def test_prompt_contains_required_fields():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc",
        skills=["Python", "Machine Learning"]
    )
    prompt = builder.build(input_data)
    
    assert "Data Scientist" in prompt
import os
import sys
import pytest
from pydantic import ValidationError

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput
from services.outreach.prompt_builder import PromptBuilder

def test_valid_outreach_input_creation():
    input_data = OutreachInput(
        job_id=1,
        job_title="Software Engineer",
        company_name="Tech Corp"
    )
    assert input_data.job_id == 1
    assert input_data.job_title == "Software Engineer"
    assert input_data.company_name == "Tech Corp"
    assert input_data.skills == []
    assert input_data.recruiter_name is None
    assert input_data.recruiter_email is None
    assert input_data.job_description is None
    assert input_data.application_url is None

def test_invalid_empty_job_title():
    with pytest.raises(ValidationError):
        OutreachInput(job_id=1, job_title="", company_name="Tech Corp")

def test_invalid_empty_company_name():
    with pytest.raises(ValidationError):
        OutreachInput(job_id=1, job_title="Engineer", company_name="")

def test_prompt_contains_required_fields():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc",
        matched_skills=["Python", "Machine Learning"]
    )
    prompt = builder.build(input_data)
    
    assert "Data Scientist" in prompt
    assert "AI Inc" in prompt
    assert "Python, Machine Learning" in prompt
    assert "CRITICAL: Avoid inventing candidate experience" in prompt
    assert "SUBJECT: <generated subject>" in prompt
    assert "BODY:" in prompt
    
def test_prompt_handles_empty_skills():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc"
    )
    prompt = builder.build(input_data)
    
    assert "Candidate's Matched Skills" not in prompt
    assert "Focus on the candidate's general strengths and projects to demonstrate capability." in prompt

def test_prompt_handles_recruiter_name():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc",
        recruiter_name="Jane Doe"
    )
    prompt = builder.build(input_data)
    
    assert "Jane Doe" in prompt
    assert "Address the email directly to Jane Doe." in prompt

def test_prompt_handles_missing_recruiter_name():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc"
    )
    prompt = builder.build(input_data)
    
    assert "Address the email professionally to the AI Inc Hiring Team" in prompt

def test_prompt_handles_job_description():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc",
        job_description="We are looking for a Python expert."
    )
    prompt = builder.build(input_data)
    
    assert "We are looking for a Python expert." in prompt
    assert "Job Description:" in prompt

def test_prompt_handles_missing_job_description():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc"
    )
    prompt = builder.build(input_data)
    
    assert "Job Description:" not in prompt

def test_prompt_handles_ats_score():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc",
        ats_score=92.5
    )
    prompt = builder.build(input_data)
    
    assert "TONE: Confident. The candidate is a strong fit. Emphasize their direct match to the requirements." in prompt

def test_prompt_handles_missing_ats_score():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc"
    )
    prompt = builder.build(input_data)
    
    assert "ATS Match Score" not in prompt

def test_prompt_handles_matched_skills():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc",
        matched_skills=["Python", "SQL"]
    )
    prompt = builder.build(input_data)
    
    assert "Candidate's Matched Skills: Python, SQL" in prompt
    assert "Naturally weave the matched skills into the narrative to prove capability." in prompt
    assert "Candidate's Available Skills" not in prompt

def test_prompt_handles_empty_matched_skills():
    builder = PromptBuilder()
    input_data = OutreachInput(
        job_id=1,
        job_title="Data Scientist",
        company_name="AI Inc",
        matched_skills=[],
        skills=["Python"]
    )
    prompt = builder.build(input_data)
    
    # When matched_skills is empty, it falls back to skills instruction (general strengths)
    assert "Focus on the candidate's general strengths and projects to demonstrate capability." in prompt
    assert "Candidate's Matched Skills" not in prompt

if __name__ == "__main__":
    pytest.main(["-v", __file__])
