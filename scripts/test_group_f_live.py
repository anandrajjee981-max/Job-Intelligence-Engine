"""
Group F - Outreach Automation (Agent 2 Pipeline)

This script is the final integration test for Group F's work.
It demonstrates how the pipeline takes the candidate's tailored resume (created by Group E),
combines it with the matched job data (created by Agent 1), and then safely batches these through
the AI email generators (Gemini -> fallback to Mistral) before securely dispatching them via Resend.
"""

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
    print("Group F - Live Integration Smoke Test")
    print("="*50)

    live_send_enabled = os.getenv("RESEND_LIVE_SEND_ENABLED", "false").lower() == "true"
    test_recipient = os.getenv("RESEND_TEST_RECIPIENT", "test@example.com")
    
    # NOTE FOR THE LEADER: 
    # To test this pipeline and receive a REAL email on your phone, you must do two things:
    # 1. Open the '.env' file in the root of the project.
    # 2. Add or update these exact two lines:
    #      RESEND_LIVE_SEND_ENABLED=true
    #      RESEND_TEST_RECIPIENT=your_real_email@gmail.com
    # Once those are set, run this script again. You will receive exactly 1 real email.

    print(f"LIVE SEND ENABLED: {live_send_enabled}")
    if live_send_enabled:
        print(f"WARNING: Will send 1 real email to {test_recipient}")
    else:
        print("Running in DRY RUN mode. No real emails will be sent.")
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

    # 2. Create sample MatchResults
    # We will test Backend, Frontend, Data, DevOps, QA as requested.
    match_results = [
        MatchResult(
            title="Backend Developer",
            company="Backend Pros",
            url="https://example.com/job/backend",
            recruiter_email=test_recipient,
            matched_skills=["Python", "FastAPI", "PostgreSQL"],
            missing_skills=["Golang"],
            match_score=85.0,
            verdict="Strong Fit"
        ),
        MatchResult(
            title="Frontend Developer",
            company="DesignStudio UI",
            url="https://example.com/job/frontend",
            recruiter_email=test_recipient,
            matched_skills=["React"],
            missing_skills=["Vue.js", "Figma", "TailwindCSS"],
            match_score=35.0,
            verdict="Not a Fit"
        ),
        MatchResult(
            title="Data Engineer",
            company="DataScale Inc",
            url="https://example.com/job/data",
            recruiter_email=test_recipient,
            matched_skills=["Python", "PostgreSQL", "AWS"],
            missing_skills=["Spark", "Airflow"],
            match_score=60.0,
            verdict="Potential Fit"
        ),
        MatchResult(
            title="DevOps Engineer",
            company="CloudOps Ltd",
            url="https://example.com/job/devops",
            recruiter_email=test_recipient,
            matched_skills=["Docker", "AWS", "Python"],
            missing_skills=["Kubernetes", "Terraform"],
            match_score=55.0,
            verdict="Potential Fit"
        ),
        MatchResult(
            title="QA Engineer",
            company="QualityFirst",
            url="https://example.com/job/qa",
            recruiter_email=test_recipient,
            matched_skills=["Python"],
            missing_skills=["Selenium", "Cypress", "Appium"],
            match_score=20.0,
            verdict="Not a Fit"
        )
    ]

    # If live send is true, we ONLY send 1 real email to avoid spamming the test recipient.
    # We will send the first one as real, and the rest as draft (missing email) to simulate a full batch without spam.
    if live_send_enabled:
        for i in range(1, len(match_results)):
            match_results[i].recruiter_email = None

    # Ensure we use a real resume. Group E creates a tailored resume for the user.
    # We will use the existing `data/resume.pdf` for this integration test.
    resume_path = os.path.join(ROOT_DIR, "data", "resume.pdf")
    if not os.path.exists(resume_path):
        print(f"ERROR: Could not find real resume at {resume_path}")
        print("Please ensure Group E's resume generation step has run or place a valid resume.pdf in the data/ folder.")
        sys.exit(1)

    # Initialize Services
    # We set fallback to mistral just in case gemini fails
    email_gen = EmailGenerator(primary_provider="gemini", fallback_provider="mistral")
    
    sender = ResendEmailSender(
        api_key=os.getenv("RESEND_API_KEY"),
        from_email=os.getenv("RESEND_FROM_EMAIL"),
        from_name=os.getenv("RESEND_FROM_NAME", "Alex Engineer"),
        dry_run=not live_send_enabled
    )

    outreach_svc = OutreachService(
        email_generator=email_gen,
        email_sender=sender,
        delay_seconds=6.0,
        max_retries=3,
        auto_send=True
    )

    print("\n[Processing Batch of 5 Jobs]")
    batch_result = outreach_svc.process_outreach(match_results, candidate_card=card, resume_pdf_path=resume_path)
    
    results = batch_result.get("results", [])
    summary = batch_result.get("summary", {})
    
    # Iterate over the processed results and print details
    for res in results:
        # Note for the Leader: The job_id here will look like a URL (e.g. "https://example.com/job/backend"). 
        # This is intentional. The system design uses the job's URL as its unique identifier (job_id) 
        # because not all job boards provide a strict numeric ID.
        print(f"\n- Job (URL ID): {res.job_id}")
        print(f"  Recipient: {res.recipient or 'None'}")
        
        # DraftResult contains the generated subject, but SendResult only returns the delivery status and message ID.
        # We use getattr to safely handle both result types.
        subject = getattr(res, "subject", "(Email Successfully Sent via Resend)")
        print(f"  Subject: {subject}")
        print(f"  Delivery Status: {res.status}")
        
        if hasattr(res, "message_id") and res.message_id:
            print(f"  Resend Message ID: {res.message_id}")

    print("\n" + "="*50)
    print("BATCH SUMMARY")
    print("="*50)
    print(json.dumps(summary, indent=2))
    
    print("\nSmoke Test Complete.")
    print("Check logs/outreach_log.json for full body contents, provider, and application history.")

if __name__ == "__main__":
    main()
