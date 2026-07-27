"""
tests/test_outreach_service.py

Unit tests for OutreachService — verifies orchestration logic, adapter
integration, failure isolation, and correct EmailGenerator delegation.
All tests are fully offline — EmailGenerator is mocked, no real API calls.
"""

import os
import sys
import pytest
from unittest.mock import MagicMock, patch, call

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.candidate_profile import MatchResult
from schemas.outreach_schema import OutreachInput, GeneratedEmail
from services.outreach.outreach_service import OutreachService
from services.outreach.exceptions import EmailGenerationError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_match_result(**overrides) -> MatchResult:
    defaults = dict(
        title="Frontend Developer",
        company="TechNova Solutions",
        url="https://example.com/job/1",
        recruiter_email="hr@technova.com",
        matched_skills=["react", "redux"],
        missing_skills=["typescript"],
        match_score=80.0,
        verdict="Strong Fit",
    )
    # job_id doesn't exist on the real MatchResult anymore, but let's allow it as extra field if needed for test logic, actually wait, job_id is pulled from hasattr(match_result, 'job_id') or match_result.url
    # so we'll just set url to be the identifier. Or we can inject job_id dynamically.
    if "job_id" in overrides:
        defaults["url"] = overrides.pop("job_id")
        
    if "job_title" in overrides:
        defaults["title"] = overrides.pop("job_title")
        
    if "company_name" in overrides:
        defaults["company"] = overrides.pop("company_name")
        
    if "job_url" in overrides:
        defaults["url"] = overrides.pop("job_url")
        
    defaults.update(overrides)
    mr = MatchResult(**defaults)
    return mr


def _make_generated_email(job_id="1", **overrides) -> GeneratedEmail:
    defaults = dict(
        job_id=job_id,
        provider_used="gemini",
        subject="Application for the Role",
        body="Dear Hiring Manager, ...",
        to_email="hr@technova.com",
        generated_at="2026-07-10T10:00:00Z",
    )
    defaults.update(overrides)
    return GeneratedEmail(**defaults)


# ---------------------------------------------------------------------------
# 1. Single MatchResult → single GeneratedEmail
# ---------------------------------------------------------------------------

def test_single_match_result_produces_one_email():
    mock_generator = MagicMock()
    mock_generator.generate.return_value = _make_generated_email("1")

    service = OutreachService(email_generator=mock_generator)
    batch_result = service.process_outreach([_make_match_result()])
    results = batch_result["results"]

    assert len(results) == 1
    assert results[0].job_id == "1"


# ---------------------------------------------------------------------------
# 2. Multiple MatchResults → multiple GeneratedEmails
# ---------------------------------------------------------------------------

def test_multiple_match_results_produce_multiple_emails():
    mock_generator = MagicMock()
    mock_generator.generate.side_effect = [
        _make_generated_email("1"),
        _make_generated_email("2"),
        _make_generated_email("3"),
    ]

    service = OutreachService(email_generator=mock_generator)
    match_results = [
        _make_match_result(job_id="1"),
        _make_match_result(job_id="2"),
        _make_match_result(job_id="3"),
    ]
    batch_result = service.process_outreach(match_results)
    results = batch_result["results"]

    assert len(results) == 3


# ---------------------------------------------------------------------------
# 3. EmailGenerator receives correctly adapted OutreachInput
# ---------------------------------------------------------------------------

def test_email_generator_receives_adapted_outreach_input():
    mock_generator = MagicMock()
    mock_generator.generate.return_value = _make_generated_email("1")

    service = OutreachService(email_generator=mock_generator)
    mr = _make_match_result(
        job_id="1",
        job_title="Backend Dev",
        company_name="ACME",
        job_url="https://acme.com/job/1",
        recruiter_email="hr@acme.com",
        matched_skills=["python", "django"],
    )
    service.process_outreach([mr])

    call_args = mock_generator.generate.call_args[0][0]
    assert isinstance(call_args, OutreachInput)
    assert call_args.job_id == "https://acme.com/job/1"
    assert call_args.job_title == "Backend Dev"
    assert call_args.company_name == "ACME"
    assert call_args.application_url == "https://acme.com/job/1"
    assert call_args.recruiter_email == "hr@acme.com"
    assert call_args.recruiter_name is None
    assert call_args.job_description is None


# ---------------------------------------------------------------------------
# 4. matched_skills are passed correctly
# ---------------------------------------------------------------------------

def test_matched_skills_passed_correctly():
    mock_generator = MagicMock()
    mock_generator.generate.return_value = _make_generated_email("1")

    service = OutreachService(email_generator=mock_generator)
    mr = _make_match_result(matched_skills=["react", "node.js"])
    service.process_outreach([mr])

    call_args = mock_generator.generate.call_args[0][0]
    assert call_args.skills == ["react", "node.js"]


# ---------------------------------------------------------------------------
# 5. missing_skills are NEVER passed as candidate skills
# ---------------------------------------------------------------------------

def test_missing_skills_never_passed():
    mock_generator = MagicMock()
    mock_generator.generate.return_value = _make_generated_email("1")

    service = OutreachService(email_generator=mock_generator)
    mr = _make_match_result(
        matched_skills=["react"],
        missing_skills=["typescript", "graphql"],
    )
    service.process_outreach([mr])

    call_args = mock_generator.generate.call_args[0][0]
    assert "typescript" not in call_args.skills
    assert "graphql" not in call_args.skills


# ---------------------------------------------------------------------------
# 6. Empty list returns empty list
# ---------------------------------------------------------------------------

def test_empty_match_results_returns_empty_list():
    mock_generator = MagicMock()
    service = OutreachService(email_generator=mock_generator)
    batch_result = service.process_outreach([])
    results = batch_result["results"]

    assert results == []
    mock_generator.generate.assert_not_called()


# ---------------------------------------------------------------------------
# 7. Failure for one job does not stop remaining jobs
# ---------------------------------------------------------------------------

def test_failure_isolation_continues_processing():
    mock_generator = MagicMock()
    mock_generator.generate.side_effect = [
        _make_generated_email("1"),
        EmailGenerationError("Provider failure for job 2"),
        _make_generated_email("3"),
    ]

    service = OutreachService(email_generator=mock_generator)
    match_results = [
        _make_match_result(job_id="1"),
        _make_match_result(job_id="2"),
        _make_match_result(job_id="3"),
    ]
    batch_result = service.process_outreach(match_results)
    results = batch_result["results"]

    assert len(results) == 2
    assert results[0].job_id == "1"
    assert results[1].job_id == "3"


# ---------------------------------------------------------------------------
# 8. EmailGenerator is called once per MatchResult
# ---------------------------------------------------------------------------

def test_generator_called_once_per_match_result():
    mock_generator = MagicMock()
    mock_generator.generate.side_effect = [
        _make_generated_email("1"),
        _make_generated_email("2"),
    ]

    service = OutreachService(email_generator=mock_generator)
    match_results = [
        _make_match_result(job_id="1"),
        _make_match_result(job_id="2"),
    ]
    service.process_outreach(match_results)

    assert mock_generator.generate.call_count == 2


# ---------------------------------------------------------------------------
# 9. GeneratedEmail results are returned correctly
# ---------------------------------------------------------------------------

def test_generated_emails_returned_correctly():
    email_1 = _make_generated_email("1", subject="Subj A", body="Body A")
    email_2 = _make_generated_email("2", subject="Subj B", body="Body B")

    mock_generator = MagicMock()
    mock_generator.generate.side_effect = [email_1, email_2]

    service = OutreachService(email_generator=mock_generator)
    match_results = [
        _make_match_result(job_id="1"),
        _make_match_result(job_id="2"),
    ]
    batch_result = service.process_outreach(match_results)
    results = batch_result["results"]

    assert results[0].subject == "Subj A"
    assert results[0].body == "Body A"
    assert results[1].subject == "Subj B"
    assert results[1].body == "Body B"


# ---------------------------------------------------------------------------
# 10. Robust Batch Processing (Retries and Throttling)
# ---------------------------------------------------------------------------

@patch("time.sleep")
def test_transient_failure_retry_success(mock_sleep):
    mock_generator = MagicMock()
    # Fails first time with 429, succeeds second time
    mock_generator.generate.side_effect = [
        Exception("HTTP 429: Too Many Requests"),
        _make_generated_email("1")
    ]
    
    service = OutreachService(email_generator=mock_generator, delay_seconds=0, max_retries=3)
    batch_result = service.process_outreach([_make_match_result(job_id="1")])
    results = batch_result["results"]
    
    assert len(results) == 1
    assert mock_generator.generate.call_count == 2
    mock_sleep.assert_called_once_with(2.0)  # base_backoff * 2^0

@patch("time.sleep")
def test_transient_failure_retry_exhausted(mock_sleep):
    mock_generator = MagicMock()
    # Fails continuously with 503
    mock_generator.generate.side_effect = Exception("503 Service Unavailable")
    
    service = OutreachService(email_generator=mock_generator, delay_seconds=0, max_retries=2)
    batch_result = service.process_outreach([_make_match_result(job_id="1")])
    results = batch_result["results"]
    
    # Should not crash the batch, just return empty list for this job
    assert len(results) == 0
    assert mock_generator.generate.call_count == 3  # 1 initial + 2 retries
    assert mock_sleep.call_count == 2

@patch("time.sleep")
def test_permanent_failure_no_retry(mock_sleep):
    mock_generator = MagicMock()
    # Fails with a permanent error not in transient list
    mock_generator.generate.side_effect = Exception("Invalid API Key")
    
    service = OutreachService(email_generator=mock_generator, delay_seconds=0, max_retries=3)
    batch_result = service.process_outreach([_make_match_result(job_id="1")])
    results = batch_result["results"]
    
    assert len(results) == 0
    assert mock_generator.generate.call_count == 1  # No retries for permanent errors
    mock_sleep.assert_not_called()

@patch("time.sleep")
def test_configurable_delay_between_requests(mock_sleep):
    mock_generator = MagicMock()
    mock_generator.generate.side_effect = [
        _make_generated_email("1"),
        _make_generated_email("2")
    ]
    
    service = OutreachService(email_generator=mock_generator, delay_seconds=10.0, max_retries=0)
    service.process_outreach([_make_match_result(job_id="1"), _make_match_result(job_id="2")])
    
    # Delay should be called exactly once (between item 1 and item 2)
    mock_sleep.assert_called_once_with(10.0)

# ---------------------------------------------------------------------------
# 11. Draft Mode vs Send Mode
# ---------------------------------------------------------------------------

from schemas.outreach_schema import DraftResult
from schemas.email_delivery_schema import SendResult
import datetime

def _make_send_result(job_id="1"):
    return SendResult(
        job_id=job_id,
        recipient="hr@acme.com",
        sender="me@myorg.com",
        delivery_provider="resend",
        status="sent",
        sent_at=datetime.datetime.now(datetime.UTC)
    )

@patch("time.sleep")
def test_draft_mode_preserves_email_and_does_not_call_sender(mock_sleep):
    mock_generator = MagicMock()
    mock_generator.generate.return_value = _make_generated_email("1")
    
    mock_sender = MagicMock()
    
    service = OutreachService(email_generator=mock_generator, email_sender=mock_sender, auto_send=False, delay_seconds=0)
    batch_result = service.process_outreach([_make_match_result(job_id="1")])
    results = batch_result["results"]
    
    assert len(results) == 1
    assert isinstance(results[0], DraftResult)
    assert results[0].job_id == "1"
    assert results[0].status == "draft"
    mock_sender.send.assert_not_called()

@patch("time.sleep")
def test_send_mode_calls_sender_and_returns_send_result(mock_sleep):
    mock_generator = MagicMock()
    mock_generator.generate.return_value = _make_generated_email("1")
    
    mock_sender = MagicMock()
    mock_sender.send.return_value = _make_send_result("1")
    
    service = OutreachService(email_generator=mock_generator, email_sender=mock_sender, auto_send=True, delay_seconds=0)
    batch_result = service.process_outreach([_make_match_result(job_id="1")])
    results = batch_result["results"]
    
    assert len(results) == 1
    assert isinstance(results[0], SendResult)
    assert results[0].job_id == "1"
    assert results[0].status == "sent"
    mock_sender.send.assert_called_once()

# ---------------------------------------------------------------------------
# 12. Batch Summary Validation
# ---------------------------------------------------------------------------

@patch("time.sleep")
def test_batch_summary_counts(mock_sleep):
    # 1 success (sent), 1 draft (missing recipient), 1 failure
    mock_generator = MagicMock()
    mock_generator.generate.side_effect = [
        _make_generated_email("1", to_email="hr@acme.com"),
        _make_generated_email("2", to_email=None),
        EmailGenerationError("Provider failed")
    ]
    
    mock_sender = MagicMock()
    mock_sender.send.return_value = _make_send_result("1")
    
    service = OutreachService(email_generator=mock_generator, email_sender=mock_sender, auto_send=True, delay_seconds=0)
    
    match_results = [
        _make_match_result(job_id="1"),
        _make_match_result(job_id="2"),
        _make_match_result(job_id="3")
    ]
    
    batch_result = service.process_outreach(match_results)
    summary = batch_result["summary"]
    
    assert summary["total_jobs"] == 3
    assert summary["generated_emails"] == 2
    assert summary["sent"] == 1
    assert summary["drafts"] == 1
    assert summary["failures"] == 1
    assert summary["skipped"] == 0

if __name__ == "__main__":
    pytest.main(["-v", __file__])
