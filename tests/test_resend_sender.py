import pytest
from datetime import datetime, timezone
from unittest.mock import patch, MagicMock

from schemas.outreach_schema import GeneratedEmail
from services.outreach.senders.resend_sender import ResendEmailSender
from services.outreach.exceptions import EmailDeliveryError

@pytest.fixture
def valid_generated_email():
    return GeneratedEmail(
        job_id="job_123",
        provider_used="gemini",
        subject="Exciting Opportunity",
        body="Hello, I am interested in this role.",
        to_email="recruiter@example.com",
        to_name="Recruiter",
        generated_at=datetime.now(timezone.utc).isoformat()
    )

def test_resend_sender_initialization():
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", from_name="Test Name", dry_run=True)
    assert sender.api_key == "test_key"
    assert sender.from_email == "test@example.com"
    assert sender.from_name == "Test Name"
    assert sender.dry_run is True

def test_sender_identity_with_name():
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", from_name="Test Name")
    assert sender._build_sender_identity() == "Test Name <test@example.com>"

def test_sender_identity_without_name():
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com")
    assert sender._build_sender_identity() == "test@example.com"

@patch("resend.Emails.send")
def test_dry_run_returns_sendresult(mock_resend_send, valid_generated_email):
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", dry_run=True)
    result = sender.send(valid_generated_email)
    
    # Assert Resend API is never called
    mock_resend_send.assert_not_called()
    
    assert result.status == "dry_run"
    assert result.dry_run is True
    assert result.message_id is None
    assert result.delivery_provider == "resend"
    assert result.recipient == "recruiter@example.com"

@patch("resend.Emails.send")
def test_missing_recipient_raises_error(mock_resend_send, valid_generated_email):
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", dry_run=False)
    
    # Remove recipient
    valid_generated_email.to_email = None
    
    with pytest.raises(EmailDeliveryError, match="Recipient email"):
        sender.send(valid_generated_email)
        
    mock_resend_send.assert_not_called()

@patch("resend.Emails.send")
def test_successful_mocked_delivery(mock_resend_send, valid_generated_email):
    # Mocking the response dictionary
    mock_resend_send.return_value = {"id": "msg_mock_12345"}
    
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", from_name="System", dry_run=False)
    result = sender.send(valid_generated_email)
    
    # Verify the parameters passed to resend.Emails.send
    mock_resend_send.assert_called_once_with({
        "from": "System <test@example.com>",
        "to": "recruiter@example.com",
        "subject": "Exciting Opportunity",
        "text": "Hello, I am interested in this role."
    })
    
    assert result.status == "sent"
    assert result.message_id == "msg_mock_12345"
    assert result.delivery_provider == "resend"
    assert result.dry_run is False
    assert result.error is None
    assert isinstance(result.sent_at, datetime)
    assert result.sent_at.tzinfo is not None

@patch("resend.Emails.send")
def test_resend_api_exception_handling(mock_resend_send, valid_generated_email):
    # Mock an API error
    mock_resend_send.side_effect = Exception("Invalid API key")
    
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", dry_run=False)
    
    with pytest.raises(EmailDeliveryError, match="Resend API failed: Invalid API key"):
        sender.send(valid_generated_email)

@patch("resend.Emails.send")
@patch("os.path.exists")
@patch("builtins.open", new_callable=MagicMock)
def test_successful_mocked_delivery_with_attachment(mock_open, mock_exists, mock_resend_send, valid_generated_email):
    mock_resend_send.return_value = {"id": "msg_mock_attach"}
    mock_exists.return_value = True
    
    mock_file = MagicMock()
    mock_file.read.return_value = b"fake_pdf_content"
    mock_open.return_value.__enter__.return_value = mock_file
    
    valid_generated_email.resume_pdf_path = "/path/to/cv.pdf"
    
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", from_name="System", dry_run=False)
    result = sender.send(valid_generated_email)
    
    mock_resend_send.assert_called_once_with({
        "from": "System <test@example.com>",
        "to": "recruiter@example.com",
        "subject": "Exciting Opportunity",
        "text": "Hello, I am interested in this role.",
        "attachments": [
            {
                "filename": "cv.pdf",
                "content": list(b"fake_pdf_content")
            }
        ]
    })
    
    assert result.status == "sent"
    assert result.message_id == "msg_mock_attach"

@patch("resend.Emails.send")
@patch("os.path.exists")
def test_invalid_attachment_path(mock_exists, mock_resend_send, valid_generated_email):
    mock_exists.return_value = False
    valid_generated_email.resume_pdf_path = "/invalid/path/to/cv.pdf"
    
    sender = ResendEmailSender(api_key="test_key", from_email="test@example.com", dry_run=False)
    
    with pytest.raises(EmailDeliveryError, match="Attachment path is invalid or file does not exist: /invalid/path/to/cv.pdf"):
        sender.send(valid_generated_email)
        
    mock_resend_send.assert_not_called()

