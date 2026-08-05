class OutreachError(Exception):
    """Base exception for the Outreach module."""
    pass

class EmailGenerationError(OutreachError):
    """Raised when email generation fails completely (all configured providers fail)."""
    pass

class EmailResponseParseError(OutreachError):
    """Raised when the AI generated output cannot be parsed into a valid email."""
    pass

class EmailDeliveryError(OutreachError):
    """Raised when an error occurs during email delivery."""
    pass
