from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional


@dataclass
class PipelineContext:
    """
    Shared state passed between all pipeline stages.

    Every module reads from and writes to this object instead of
    exchanging multiple independent parameters.

    Flow:
        Scraper
            ↓
        JD Intelligence
            ↓
        Resume Intelligence
            ↓
        Outreach
            ↓
        Analytics
    """

    # ==========================================================
    # Pipeline Metadata
    # ==========================================================

    pipeline_id: Optional[str] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    metadata: Dict[str, Any] = field(default_factory=dict)

    # ==========================================================
    # Job Intelligence
    # ==========================================================

    raw_job: Optional[Any] = None
    structured_jd: Optional[Any] = None

    # ==========================================================
    # Resume Intelligence
    # ==========================================================

    raw_resume: Optional[Any] = None
    structured_resume: Optional[Any] = None

    ats_report: Optional[Any] = None

    optimized_resume: Optional[Any] = None

    rewritten_resume: Optional[Any] = None

    rendered_resume: Optional[Any] = None

    resume_pdf_path: Optional[str] = None

    # ==========================================================
    # Matching
    # ==========================================================

    candidate_card: Optional[Any] = None

    match_result: Optional[Any] = None

    # ==========================================================
    # Outreach
    # ==========================================================

    outreach_input: Optional[Any] = None

    generated_email: Optional[Any] = None

    send_result: Optional[Any] = None

    # ==========================================================
    # Analytics
    # ==========================================================

    events: list = field(default_factory=list)

    # ==========================================================
    # Errors
    # ==========================================================

    errors: list = field(default_factory=list)

    # ==========================================================
    # Helper Methods
    # ==========================================================

    def add_event(self, stage: str, message: str):
        self.events.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "stage": stage,
            "message": message
        })

    def add_error(self, stage: str, error: str):
        self.errors.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "stage": stage,
            "error": error
        })

    @property
    def has_errors(self) -> bool:
        return len(self.errors) > 0

    def summary(self) -> dict:
        return {
            "pipeline_id": self.pipeline_id,
            "events": len(self.events),
            "errors": len(self.errors),
            "has_resume": self.structured_resume is not None,
            "has_jd": self.structured_jd is not None,
            "has_match": self.match_result is not None,
            "resume_rendered": self.resume_pdf_path is not None,
            "email_generated": self.generated_email is not None,
            "email_sent": self.send_result is not None,
        }