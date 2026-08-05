"""
services/outreach/integration/agent1_adapter.py

Adapter that converts Agent 1 (Resume Matcher) output into Agent 2
(Cold Email Generator) input.  Pure data transformation — no business
filtering (verdict/score thresholds) is applied here.
"""

import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.candidate_profile import MatchResult, CandidateCard
from schemas.outreach_schema import OutreachInput


class Agent1OutreachAdapter:
    """Converts Agent 1 MatchResult and CandidateCard into Agent 2 OutreachInput.

    Field mapping:
        MatchResult.job_id          → OutreachInput.job_id
        MatchResult.job_title       → OutreachInput.job_title
        MatchResult.company_name    → OutreachInput.company_name
        MatchResult.matched_skills  → OutreachInput.skills & matched_skills
        MatchResult.missing_skills  → OutreachInput.missing_skills
        MatchResult.recruiter_email → OutreachInput.recruiter_email
        MatchResult.job_url         → OutreachInput.application_url
        MatchResult.match_score     → OutreachInput.ats_score
        CandidateCard.name          → OutreachInput.candidate_name
        CandidateCard.strengths     → OutreachInput.candidate_strengths
        CandidateCard.projects      → OutreachInput.projects
    """

    @staticmethod
    def to_outreach_input(match_result: MatchResult, candidate_card: CandidateCard = None, resume_pdf_path: str = None) -> OutreachInput:
        """Convert a single MatchResult into an OutreachInput."""
        return OutreachInput(
            job_id=match_result.job_id if hasattr(match_result, 'job_id') else match_result.url,
            job_title=match_result.title,
            company_name=match_result.company,
            skills=list(match_result.matched_skills),
            recruiter_email=match_result.recruiter_email,
            application_url=match_result.url,
            recruiter_name=None,
            job_description=None,
            ats_score=match_result.match_score,
            matched_skills=list(match_result.matched_skills),
            missing_skills=list(match_result.missing_skills),
            candidate_name=candidate_card.name if candidate_card else None,
            candidate_strengths=list(candidate_card.strengths) if candidate_card else None,
            projects=list(candidate_card.projects) if candidate_card else None,
            resume_pdf_path=resume_pdf_path
        )

    @staticmethod
    def to_outreach_inputs(match_results: list[MatchResult], candidate_card: CandidateCard = None, resume_pdf_path: str = None) -> list[OutreachInput]:
        """Convert a list of MatchResult objects into a list of OutreachInput objects."""
        return [
            Agent1OutreachAdapter.to_outreach_input(mr, candidate_card, resume_pdf_path)
            for mr in match_results
        ]
