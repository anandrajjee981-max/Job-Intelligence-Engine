"""
tests/test_agent1_adapter.py

Unit tests for Agent1OutreachAdapter — verifies the MatchResult → OutreachInput
field mapping is correct and that missing_skills are never leaked into skills.
All tests are fully offline — no API calls.
"""

import os
import sys
import pytest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.candidate_profile import MatchResult
from schemas.outreach_schema import OutreachInput
from services.outreach.integration.agent1_adapter import Agent1OutreachAdapter


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_match_result(**overrides) -> MatchResult:
    """Build a MatchResult with sensible defaults, overridden as needed."""
    defaults = dict(
        job_id="1",
        job_title="Frontend Developer",
        company_name="TechNova Solutions",
        job_url="https://example.com/job/1",
        recruiter_email="hr@technova.com",
        matched_skills=["react", "redux", "tailwind css"],
        missing_skills=["typescript", "graphql"],
        match_score=100.0,
        verdict="Strong Fit",
    )
    defaults.update(overrides)
    return MatchResult(**defaults)


# ---------------------------------------------------------------------------
# 1. Valid conversion
# ---------------------------------------------------------------------------

def test_valid_match_result_converts_to_outreach_input():
    mr = _make_match_result()
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert isinstance(result, OutreachInput)


# ---------------------------------------------------------------------------
# 2–4. Direct field mappings
# ---------------------------------------------------------------------------

def test_job_id_maps_correctly():
    mr = _make_match_result(job_id="42")
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.job_id == "42"


def test_job_title_maps_correctly():
    mr = _make_match_result(job_title="Backend Engineer")
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.job_title == "Backend Engineer"


def test_company_name_maps_correctly():
    mr = _make_match_result(company_name="ACME Corp")
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.company_name == "ACME Corp"


# ---------------------------------------------------------------------------
# 5–6. Skills mapping — only matched_skills, never missing_skills
# ---------------------------------------------------------------------------

def test_matched_skills_map_to_skills():
    mr = _make_match_result(matched_skills=["python", "fastapi"])
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.skills == ["python", "fastapi"]


def test_missing_skills_are_not_added_to_skills():
    mr = _make_match_result(
        matched_skills=["react"],
        missing_skills=["typescript", "graphql"],
    )
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert "typescript" not in result.skills
    assert "graphql" not in result.skills
    assert result.skills == ["react"]


# ---------------------------------------------------------------------------
# 7–8. Recruiter email mapping
# ---------------------------------------------------------------------------

def test_recruiter_email_maps_correctly():
    mr = _make_match_result(recruiter_email="recruiter@example.com")
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.recruiter_email == "recruiter@example.com"


def test_missing_recruiter_email_maps_as_none():
    mr = _make_match_result(recruiter_email=None)
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.recruiter_email is None


# ---------------------------------------------------------------------------
# 9. job_url → application_url
# ---------------------------------------------------------------------------

def test_job_url_maps_to_application_url():
    mr = _make_match_result(job_url="https://example.com/apply/99")
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.application_url == "https://example.com/apply/99"


# ---------------------------------------------------------------------------
# 10–11. Defaults for fields Agent 1 doesn't provide
# ---------------------------------------------------------------------------

def test_recruiter_name_defaults_to_none():
    mr = _make_match_result()
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.recruiter_name is None


def test_job_description_defaults_to_none():
    mr = _make_match_result()
    result = Agent1OutreachAdapter.to_outreach_input(mr)
    assert result.job_description is None


# ---------------------------------------------------------------------------
# 12–13. List conversion
# ---------------------------------------------------------------------------

def test_list_conversion_converts_multiple_results():
    results = [
        _make_match_result(job_id="1", job_title="Dev A"),
        _make_match_result(job_id="2", job_title="Dev B"),
        _make_match_result(job_id="3", job_title="Dev C"),
    ]
    outputs = Agent1OutreachAdapter.to_outreach_inputs(results)
    assert len(outputs) == 3
    assert outputs[0].job_id == "1"
    assert outputs[1].job_id == "2"
    assert outputs[2].job_id == "3"


def test_empty_input_list_returns_empty_output_list():
    outputs = Agent1OutreachAdapter.to_outreach_inputs([])
    assert outputs == []


if __name__ == "__main__":
    pytest.main(["-v", __file__])
