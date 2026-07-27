from abc import ABC, abstractmethod
from schemas.outreach_schema import GeneratedEmail
from schemas.email_delivery_schema import SendResult

class BaseEmailSender(ABC):
    """Abstract base class for email senders."""

    @abstractmethod
    def send(self, generated_email: GeneratedEmail) -> SendResult:
        """
        Send an email and return a SendResult.
        
        Args:
            generated_email: The email content to send.
            
        Returns:
            SendResult representing the outcome of the delivery attempt.
        """
        pass
