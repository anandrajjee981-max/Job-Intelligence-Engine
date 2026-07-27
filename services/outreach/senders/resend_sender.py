import os
import resend
from typing import Optional
from datetime import datetime, timezone

from schemas.outreach_schema import GeneratedEmail
from schemas.email_delivery_schema import SendResult
from services.outreach.senders.base_sender import BaseEmailSender
from services.outreach.exceptions import EmailDeliveryError
from utils.logger import JobLogger

class ResendEmailSender(BaseEmailSender):
    """
    Email sender implementation using the Resend API.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
        dry_run: bool = True
    ):
        """
        Initialize the ResendEmailSender.
        
        Args:
            api_key: The Resend API key (defaults to RESEND_API_KEY env).
            from_email: The sender email address (defaults to RESEND_FROM_EMAIL env).
            from_name: The sender name (defaults to RESEND_FROM_NAME env).
            dry_run: If True, do not actually call the Resend API.
        """
        self.api_key = api_key or os.getenv("RESEND_API_KEY")
        self.from_email = from_email or os.getenv("RESEND_FROM_EMAIL")
        self.from_name = from_name or os.getenv("RESEND_FROM_NAME")
        self.dry_run = dry_run
        
        self.logger = JobLogger.get_logger()
        
        if not self.api_key:
            self.logger.warning("ResendEmailSender initialized without an API key (RESEND_API_KEY). Real sending will fail.")
            
        if not self.from_email:
            self.logger.warning("ResendEmailSender initialized without a from_email (RESEND_FROM_EMAIL).")
        
        if self.api_key:
            resend.api_key = self.api_key

    def _build_sender_identity(self) -> str:
        """Construct the 'from' field."""
        if self.from_name:
            return f"{self.from_name} <{self.from_email}>"
        return self.from_email

    def send(self, generated_email: GeneratedEmail) -> SendResult:
        """
        Send the generated email using Resend (or simulate if dry_run=True).
        """
        job_id = generated_email.job_id
        recipient = generated_email.to_email
        sender_identity = self._build_sender_identity()

        self.logger.info(f"ResendEmailSender: Delivery attempt started for job_id={job_id}")

        # Recipient validation
        if not recipient:
            self.logger.error(f"ResendEmailSender: Missing recipient for job_id={job_id}")
            raise EmailDeliveryError("Recipient email (to_email) is missing.")

        if self.dry_run:
            self.logger.info(f"ResendEmailSender: Dry run completed for job_id={job_id} (No API call made)")
            return SendResult(
                job_id=job_id,
                recipient=recipient,
                sender=sender_identity,
                delivery_provider="resend",
                status="dry_run",
                message_id=None,
                error=None,
                sent_at=datetime.now(timezone.utc),
                dry_run=True
            )

        # Build request parameters
        params = {
            "from": sender_identity,
            "to": recipient,
            "subject": generated_email.subject,
            "text": generated_email.body
        }
        
        # Attach resume PDF if provided
        if generated_email.resume_pdf_path:
            pdf_path = generated_email.resume_pdf_path
            self.logger.info(f"ResendEmailSender: Attaching resume from {pdf_path}")
            
            if not os.path.exists(pdf_path):
                self.logger.error(f"ResendEmailSender: Attachment path is invalid or file does not exist: {pdf_path}")
                raise EmailDeliveryError(f"Attachment path is invalid or file does not exist: {pdf_path}")
                
            try:
                with open(pdf_path, "rb") as f:
                    file_content = f.read()
                    
                params["attachments"] = [
                    {
                        "filename": os.path.basename(pdf_path),
                        "content": list(file_content)
                    }
                ]
            except Exception as e:
                self.logger.error(f"ResendEmailSender: Failed to read attachment {pdf_path}: {e}")
                raise EmailDeliveryError(f"Failed to read attachment {pdf_path}: {e}") from e

        self.logger.info(f"ResendEmailSender: Making Resend API call for job_id={job_id}")
        
        try:
            # Ensure the module-level api_key is correct before sending
            resend.api_key = self.api_key
            response = resend.Emails.send(params)
            
            # The SDK might return a dict or an object depending on the version.
            # In 2.33.0, it's typically a dict-like object with 'id'
            message_id = response.get("id") if isinstance(response, dict) else getattr(response, "id", str(response))
            
            self.logger.info(f"ResendEmailSender: Successful send for job_id={job_id}, message_id={message_id}")
            
            return SendResult(
                job_id=job_id,
                recipient=recipient,
                sender=sender_identity,
                delivery_provider="resend",
                status="sent",
                message_id=message_id,
                error=None,
                sent_at=datetime.now(timezone.utc),
                dry_run=False
            )
            
        except Exception as e:
            # Catching generic Exception to also catch resend.exceptions.ResendError and network errors
            error_msg = str(e)
            self.logger.error(f"ResendEmailSender: Failed send for job_id={job_id} - Error: {error_msg}")
            raise EmailDeliveryError(f"Resend API failed: {error_msg}") from e
