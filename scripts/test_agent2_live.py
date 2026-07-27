import os
import sys
import json
from dotenv import load_dotenv

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.candidate_profile import CandidateCard, MatchResult
from services.outreach.outreach_service import OutreachService
from services.outreach.email_generator import EmailGenerator
from services.outreach.senders.resend_sender import ResendEmailSender

def main():
    load_dotenv()
    
    print("="*50)
    print("Agent 2 Live Smoke Test")
    print("="*50)

    # 1. Create sample CandidateCard
    card = CandidateCard(
        name="Alex Engineer",
        skills=["Python", "FastAPI", "React", "PostgreSQL", "Docker", "AWS"],
        projects=[
            "Built a scalable microservice architecture handling 1M+ requests/day",
            "Developed an AI-powered resume parser"
        ],
        strengths=[
            "Strong system design skills",
            "Proficient in modern backend frameworks",
            "Experience with cloud deployments",
            "Excellent problem-solving ability",
            "Effective communicator in remote teams"
        ]
    )

    # 2. Create sample MatchResult (High ATS Score)
    mr_high = MatchResult(
        title="Senior Backend Engineer",
        company="TechCorp Inc.",
        url="https://example.com/job/high",
        recruiter_email=os.getenv("RESEND_TEST_RECIPIENT", "test@example.com"),
        matched_skills=["Python", "FastAPI", "PostgreSQL", "AWS"],
        missing_skills=["Kubernetes"],
        match_score=85.5,
        verdict="Strong Fit"
    )

    # 3. Create sample MatchResult (Low ATS Score)
    mr_low = MatchResult(
        title="Frontend Developer",
        company="DesignStudio UI",
        url="https://example.com/job/low",
        recruiter_email=os.getenv("RESEND_TEST_RECIPIENT", "test@example.com"),
        matched_skills=["React"],
        missing_skills=["Vue.js", "Figma", "TailwindCSS"],
        match_score=25.0,
        verdict="Not a Fit"
    )

    # Ensure a dummy resume exists
    resume_path = os.path.join(ROOT_DIR, "data", "sample_resume.pdf")
    if not os.path.exists(resume_path):
        os.makedirs(os.path.dirname(resume_path), exist_ok=True)
        with open(resume_path, "wb") as f:
            f.write(b"%PDF-1.4 dummy pdf content for testing attachment")

    # Initialize Services
    email_gen = EmailGenerator(primary_provider="gemini")
    
    live_send_enabled = os.getenv("RESEND_LIVE_SEND_ENABLED", "false").lower() == "true"
    
    sender = ResendEmailSender(
        api_key=os.getenv("RESEND_API_KEY"),
        from_email=os.getenv("RESEND_FROM_EMAIL"),
        from_name=os.getenv("RESEND_FROM_NAME", "Agent 2 Testing"),
        dry_run=not live_send_enabled
    )

    outreach_svc = OutreachService(
        email_generator=email_gen,
        email_sender=sender,
        delay_seconds=2.0,
        max_retries=1,
        auto_send=True
    )

    print("\n[Processing Job 1 - High ATS Score]")
    results_high = outreach_svc.process_outreach([mr_high], candidate_card=card, resume_pdf_path=resume_path)
    
    if results_high:
        res = results_high[0]
        print(f"\nDelivery Status: {res.status}")
        print(f"Message ID: {res.message_id if hasattr(res, 'message_id') else 'N/A'}")
        
    print("\n" + "-"*50)
    print("\n[Processing Job 2 - Low ATS Score]")
    results_low = outreach_svc.process_outreach([mr_low], candidate_card=card, resume_pdf_path=resume_path)

    if results_low:
        res = results_low[0]
        print(f"\nDelivery Status: {res.status}")
        print(f"Message ID: {res.message_id if hasattr(res, 'message_id') else 'N/A'}")

    print("\n" + "="*50)
    print("Smoke Test Complete.")
    print("Check logs/outreach_log.json for full body contents and application history.")

if __name__ == "__main__":
    main()
