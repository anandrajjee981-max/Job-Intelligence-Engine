"""
services/outreach/outreach_service.py

Group F - Outreach Orchestrator

This module is the core engine for Group F's AI Outreach Automation pipeline (Agent 2).
It is specifically designed to work seamlessly with Group E's Resume Rewrite pipeline.

Workflow:
1. Group E analyzes a generic resume and generates a tailored `resume.pdf` for the candidate.
2. Agent 1 (Resume Matcher) matches this profile against scraped jobs, returning a `CandidateCard` and a list of `MatchResult` objects.
3. This OutreachService steps in:
    - It maps the matched data via `Agent1OutreachAdapter`.
    - It utilizes `EmailGenerator` (powered by Gemini with Mistral fallbacks) to write a highly contextual cold email.
    - It safely passes the email and Group E's `resume.pdf` to the `ResendEmailSender`.
4. Batch execution is highly fault-tolerant: A failure in one email generation or delivery will NEVER stop the entire batch.
"""

import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.candidate_profile import MatchResult, CandidateCard
from schemas.outreach_schema import GeneratedEmail, DraftResult
from schemas.email_delivery_schema import SendResult
from services.outreach.email_generator import EmailGenerator
from services.outreach.integration.agent1_adapter import Agent1OutreachAdapter
from utils.logger import JobLogger
from utils.outreach_logger import OutreachLogger

import time

class OutreachService:
    """Orchestrates the Agent 1 → Agent 2 pipeline.

    Receives Agent 1 MatchResult objects, converts them to
    OutreachInput via the adapter, and feeds them to the existing
    EmailGenerator.  Does NOT duplicate any provider, prompt-building,
    or fallback logic — it reuses EmailGenerator as-is.
    """

    def __init__(
        self,
        email_generator: EmailGenerator,
        email_sender=None,
        delay_seconds: float = 5.0,
        max_retries: int = 3,
        auto_send: bool = False
    ):
        self.email_generator = email_generator
        self.email_sender = email_sender
        self.logger = JobLogger.get_logger()
        self.delay_seconds = delay_seconds
        self.max_retries = max_retries
        self.auto_send = auto_send

    def _is_transient_error(self, e: Exception) -> bool:
        """Determine if an error is transient (e.g., rate limit, timeout)."""
        error_str = str(e).lower()
        transient_keywords = ["429", "timeout", "unavailable", "too many requests", "503", "504"]
        return any(keyword in error_str for keyword in transient_keywords)

    def _generate_with_retry(self, outreach_input) -> GeneratedEmail:
        """Attempt to generate an email with exponential backoff for transient errors."""
        base_backoff = 2.0  # Base delay in seconds
        
        for attempt in range(self.max_retries + 1):
            try:
                return self.email_generator.generate(outreach_input)
            except Exception as e:
                if attempt < self.max_retries and self._is_transient_error(e):
                    delay = base_backoff * (2 ** attempt)
                    self.logger.warning(
                        f"OutreachService: Transient error for job_id={outreach_input.job_id}. "
                        f"Retry {attempt + 1}/{self.max_retries} in {delay}s. Error: {e}"
                    )
                    if delay > 0:
                        time.sleep(delay)
                else:
                    # Permanent failure or max retries exhausted
                    raise e

    def process_outreach(self, match_results: list[MatchResult], candidate_card: CandidateCard = None, resume_pdf_path: str = None) -> list:
        """Process a batch of MatchResult objects.
        
        If auto_send is True and recipient exists, generates emails and sends them.
        If recipient is missing or auto_send is False, generates emails and saves them as drafts.

        Returns:
            A dictionary with the batch summary and results:
            {
                "results": list[Union[DraftResult, SendResult]],
                "summary": {
                    "total_jobs": int,
                    "generated_emails": int,
                    "sent": int,
                    "drafts": int,
                    "failures": int,
                    "skipped": int
                }
            }
        """
        summary = {
            "total_jobs": len(match_results),
            "generated_emails": 0,
            "sent": 0,
            "drafts": 0,
            "failures": 0,
            "skipped": 0
        }

        if not match_results:
            return {"results": [], "summary": summary}

        processed_results = []

        for match_result in match_results:
            try:
                outreach_input = Agent1OutreachAdapter.to_outreach_input(match_result, candidate_card, resume_pdf_path)
                email = self._generate_with_retry(outreach_input)
                
                # Check if we should fallback to draft because of missing recipient
                missing_recipient = not email.to_email
                
                if self.auto_send and self.email_sender and not missing_recipient:
                    result = self.email_sender.send(email)
                    processed_results.append(result)
                    self.logger.info(f"OutreachService: Email sent for job_id={email.job_id}")
                    
                    # Log Application Event
                    OutreachLogger.log_attempt(
                        job_id=email.job_id,
                        company=match_result.company,
                        role=match_result.title,
                        recipient=email.to_email,
                        ats_score=match_result.match_score,
                        subject=email.subject,
                        body=email.body,
                        resume_attached=bool(email.resume_pdf_path),
                        status="sent",
                        provider=email.provider_used,
                        message_id=result.message_id
                    )
                    summary["generated_emails"] += 1
                    summary["sent"] += 1
                else:
                    status_reason = "draft"
                    if missing_recipient and self.auto_send:
                        status_reason = "draft (missing recipient)"
                        self.logger.info(f"OutreachService: Missing recruiter email, falling back to draft for job_id={email.job_id}")

                    result = DraftResult(
                        job_id=email.job_id,
                        subject=email.subject,
                        body=email.body,
                        recipient=email.to_email,
                        generated_at=email.generated_at
                    )
                    processed_results.append(result)
                    self.logger.info(f"OutreachService: Draft created for job_id={email.job_id}")
                    
                    # Log Application Event
                    OutreachLogger.log_attempt(
                        job_id=email.job_id,
                        company=match_result.company,
                        role=match_result.title,
                        recipient=email.to_email,
                        ats_score=match_result.match_score,
                        subject=email.subject,
                        body=email.body,
                        resume_attached=bool(email.resume_pdf_path),
                        status=status_reason,
                        provider=email.provider_used
                    )
                    summary["generated_emails"] += 1
                    summary["drafts"] += 1
                
                # Apply configurable pacing delay between requests (skip after the last item)
                if self.delay_seconds > 0 and match_result != match_results[-1]:
                    time.sleep(self.delay_seconds)

            except Exception as e:
                self.logger.error(
                    f"OutreachService: Outreach processing failed for "
                    f"job_id={getattr(match_result, 'job_id', getattr(match_result, 'url', 'unknown'))} — {type(e).__name__}: {e}"
                )
                
                OutreachLogger.log_attempt(
                    job_id=getattr(match_result, 'job_id', getattr(match_result, 'url', 'unknown')),
                    company=match_result.company,
                    role=match_result.title,
                    recipient=match_result.recruiter_email,
                    ats_score=match_result.match_score,
                    subject="Failed Generation",
                    body="",
                    resume_attached=False,
                    status="error",
                    provider=None,
                    error=str(e)
                )
                summary["failures"] += 1

        self.logger.info(
            f"OutreachService: Batch complete — "
            f"{len(processed_results)}/{len(match_results)} items processed successfully"
        )
        return {"results": processed_results, "summary": summary}
