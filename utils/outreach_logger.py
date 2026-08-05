import os
import json
from datetime import datetime, timezone

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(ROOT_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "outreach_log.json")

class OutreachLogger:
    @staticmethod
    def _ensure_dir():
        if not os.path.exists(LOG_DIR):
            os.makedirs(LOG_DIR)
            
    @staticmethod
    def _read_logs() -> list:
        OutreachLogger._ensure_dir()
        if not os.path.exists(LOG_FILE):
            return []
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                content = f.read()
                return json.loads(content) if content else []
        except Exception:
            return []

    @staticmethod
    def log_attempt(job_id, company, role, recipient, ats_score, subject, body, resume_attached, status, provider=None, message_id=None, error=None):
        logs = OutreachLogger._read_logs()
        
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "job_id": job_id,
            "company": company,
            "role": role,
            "recipient": recipient,
            "ats_score": ats_score,
            "subject": subject,
            "body": body,
            "resume_attached": resume_attached,
            "provider": provider,
            "delivery_status": status,
            "message_id": message_id,
            "error": error
        }
        
        logs.append(entry)
        
        try:
            with open(LOG_FILE, "w", encoding="utf-8") as f:
                json.dump(logs, f, indent=2)
        except Exception as e:
            # We silently fail so logging doesn't break the main workflow
            print(f"[OutreachLogger] Error saving log: {e}")
