"""
scripts/test_agent1_agent2_integration.py

Manual integration script demonstrating the Agent 1 → Agent 2 pipeline:

    Synthetic MatchResult(s)
        → Agent1OutreachAdapter
        → OutreachInput
        → EmailGenerator
        → GeneratedEmail

IMPORTANT:
    - Does NOT call Agent 1's real Gemini extraction — uses synthetic data.
    - Uses the real Gemini Agent 2 provider ONLY when GEMINI_API_KEY is set.
    - Do NOT execute this script automatically during CI/CD or pytest.
    - Run manually:  python scripts/test_agent1_agent2_integration.py
"""

import os
import sys

# Ensure project root is in Python path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from schemas.candidate_profile import MatchResult
from services.outreach.integration.agent1_adapter import Agent1OutreachAdapter
from services.outreach.outreach_service import OutreachService
from services.outreach.email_generator import EmailGenerator


def get_synthetic_match_results() -> list[MatchResult]:
    """Synthetic Agent 1 output — mirrors real MatchResult shape."""
    return [
        MatchResult(
            job_id="1",
            job_title="Frontend Developer",
            company_name="TechNova Solutions",
            job_url="https://example.com/job/1",
            recruiter_email="hr@technova.com",
            matched_skills=["react", "redux", "tailwind css"],
            missing_skills=[],
            match_score=100.0,
            verdict="Strong Fit",
        ),
        MatchResult(
            job_id="2",
            job_title="MERN Stack Developer",
            company_name="CodeCrafters Pvt Ltd",
            job_url="https://example.com/job/2",
            recruiter_email="careers@codecrafters.io",
            matched_skills=["mongodb", "express", "react", "node.js", "rest api"],
            missing_skills=[],
            match_score=100.0,
            verdict="Strong Fit",
        ),
        MatchResult(
            job_id="3",
            job_title="Data Engineer",
            company_name="DataFlow Inc",
            job_url="https://example.com/job/3",
            recruiter_email=None,
            matched_skills=["python"],
            missing_skills=["spark", "airflow", "kafka"],
            match_score=25.0,
            verdict="Not a Fit",
        ),
    ]


def main():
    print("=" * 60)
    print("Agent 1 → Agent 2 Integration Test (Manual)")
    print("=" * 60)

    # ---- Step 1: Synthetic Agent 1 output ----
    match_results = get_synthetic_match_results()
    print(f"\n[Step 1] Loaded {len(match_results)} synthetic MatchResult(s)")
    for mr in match_results:
        print(f"  - job_id={mr.job_id}  {mr.job_title} @ {mr.company_name}  "
              f"({mr.verdict}, {mr.match_score}%)")

    # ---- Step 2: Adapter conversion ----
    outreach_inputs = Agent1OutreachAdapter.to_outreach_inputs(match_results)
    print(f"\n[Step 2] Adapter produced {len(outreach_inputs)} OutreachInput(s)")
    for oi in outreach_inputs:
        print(f"  - job_id={oi.job_id}  skills={oi.skills}  "
              f"email={oi.recruiter_email}  url={oi.application_url}")

    # ---- Step 3: Email generation (real API only if key is set) ----
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "dummy_key_for_testing":
        print("\n[Step 3] SKIPPED: GEMINI_API_KEY not set — no live email generation.")
        print("         Set the env var and re-run to test with real Gemini provider.")
        return

    print(f"\n[Step 3] GEMINI_API_KEY found — generating emails via EmailGenerator...")
    generator = EmailGenerator(primary_provider="gemini")
    service = OutreachService(email_generator=generator)
    emails = service.generate_emails(match_results)

    print(f"\n[Result] {len(emails)} email(s) generated successfully:")
    for email in emails:
        print("-" * 40)
        print(f"  Job ID   : {email.job_id}")
        print(f"  Provider : {email.provider_used}")
        print(f"  Subject  : {email.subject}")
        print(f"  To Email : {email.to_email}")
        print(f"  Body (first 200 chars):")
        print(f"    {email.body[:200]}...")

    print("\n" + "=" * 60)
    print("Integration test complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()
