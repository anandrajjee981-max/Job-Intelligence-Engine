import os
import sys
from datetime import datetime, timezone
from dotenv import load_dotenv

# Ensure we can import from the project root
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import GeneratedEmail
from services.outreach.senders.resend_sender import ResendEmailSender

def main():
    print("==================================================")
    print("      RESEND EMAIL SENDER - LIVE SMOKE TEST       ")
    print("==================================================")
    
    # Load environment configuration safely
    load_dotenv()
    
    api_key = os.getenv("RESEND_API_KEY")
    from_email = os.getenv("RESEND_FROM_EMAIL")
    from_name = os.getenv("RESEND_FROM_NAME", "Job Intelligence Engine")
    live_send_enabled = os.getenv("RESEND_LIVE_SEND_ENABLED", "false").lower() == "true"
    test_recipient = os.getenv("RESEND_TEST_RECIPIENT")
    
    if not api_key:
        print("[-] RESEND_API_KEY is not configured in the environment.")
        print("[-] Exiting smoke test cleanly. No attempt made.")
        sys.exit(0)
        
    if not from_email:
        print("[-] RESEND_FROM_EMAIL is not configured in the environment.")
        print("[-] Exiting smoke test cleanly. No attempt made.")
        sys.exit(0)
        
    # Synthetic email
    synthetic_email = GeneratedEmail(
        job_id="smoke_test_123",
        provider_used="gemini",
        subject="Integration Test - Outreach System",
        body="This is a test email from the Job Intelligence Engine smoke test script.\n\nBest,\nSystem",
        to_email=test_recipient if test_recipient else "missing_recipient@example.com",
        to_name="Test Recipient",
        generated_at=datetime.now(timezone.utc).isoformat()
    )

    print("[+] Configuration loaded successfully.")
    
    dry_run = True
    
    if live_send_enabled:
        if not test_recipient:
            print("[-] RESEND_LIVE_SEND_ENABLED is true, but RESEND_TEST_RECIPIENT is missing.")
            print("[-] Refusing to send a real email without a designated test recipient.")
            print("[-] Falling back to dry-run mode.")
        else:
            print("[!] LIVE SEND ENABLED. WILL ATTEMPT TO SEND REAL EMAIL.")
            print(f"[!] Sending to designated test recipient: {test_recipient}")
            dry_run = False
    else:
        print("[*] Dry run mode (default). No real emails will be sent.")
        
    sender = ResendEmailSender(
        api_key=api_key,
        from_email=from_email,
        from_name=from_name,
        dry_run=dry_run
    )
    
    try:
        result = sender.send(synthetic_email)
        print("\n=== DELIVERY RESULT ===")
        print(f"Provider:    {result.delivery_provider}")
        print(f"Status:      {result.status}")
        print(f"Dry Run:     {result.dry_run}")
        if result.message_id:
            print(f"Message ID:  {result.message_id}")
        if result.error:
            print(f"Error:       {result.error}")
        print("=======================\n")
    except Exception as e:
        print(f"\n[-] Delivery failed with an exception: {type(e).__name__}")
        print(f"[-] Details: {e}\n")

if __name__ == "__main__":
    main()
