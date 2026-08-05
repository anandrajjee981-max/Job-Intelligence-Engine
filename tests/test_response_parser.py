import pytest
from services.outreach.response_parser import EmailResponseParser
from services.outreach.exceptions import EmailResponseParseError

def test_valid_response():
    text = "SUBJECT: Application\nBODY:\nDear Hiring Manager,\n\nI am writing..."
    subject, body = EmailResponseParser.parse(text)
    assert subject == "Application"
    assert body == "Dear Hiring Manager,\n\nI am writing..."

def test_leading_trailing_whitespace():
    text = "   \n  SUBJECT:   Application   \nBODY:   \nDear Hiring Manager,\n\nI am writing...   \n  "
    subject, body = EmailResponseParser.parse(text)
    assert subject == "Application"
    assert body == "Dear Hiring Manager,\n\nI am writing..."

def test_multi_line_body():
    text = "SUBJECT: App\nBODY:\nLine 1\nLine 2\nLine 3"
    subject, body = EmailResponseParser.parse(text)
    assert body == "Line 1\nLine 2\nLine 3"

def test_empty_response():
    with pytest.raises(EmailResponseParseError, match="Response is empty or whitespace-only."):
        EmailResponseParser.parse("")

def test_whitespace_only_response():
    with pytest.raises(EmailResponseParseError, match="Response is empty or whitespace-only."):
        EmailResponseParser.parse("   \n  \t  ")

def test_none_response():
    with pytest.raises(EmailResponseParseError, match="Response is None."):
        EmailResponseParser.parse(None)

def test_missing_subject_marker():
    text = "Application\nBODY:\nDear Hiring Manager,"
    with pytest.raises(EmailResponseParseError, match="Response is missing SUBJECT: or BODY: markers."):
        EmailResponseParser.parse(text)

def test_missing_body_marker():
    text = "SUBJECT: Application\nDear Hiring Manager,"
    with pytest.raises(EmailResponseParseError, match="Response is missing SUBJECT: or BODY: markers."):
        EmailResponseParser.parse(text)

def test_empty_subject():
    text = "SUBJECT: \nBODY:\nDear Hiring Manager,"
    with pytest.raises(EmailResponseParseError, match="Parsed subject is empty."):
        EmailResponseParser.parse(text)

def test_empty_body():
    text = "SUBJECT: Application\nBODY:   \n"
    with pytest.raises(EmailResponseParseError, match="Parsed body is empty."):
        EmailResponseParser.parse(text)

def test_additional_colons():
    text = "SUBJECT: Re: Application for Developer\nBODY:\nHere is a list:\n1: item\n2: item"
    subject, body = EmailResponseParser.parse(text)
    assert subject == "Re: Application for Developer"
    assert body == "Here is a list:\n1: item\n2: item"

def test_body_word_inside_body():
    text = "SUBJECT: Application\nBODY:\nHere is the BODY of the email."
    subject, body = EmailResponseParser.parse(text)
    assert body == "Here is the BODY of the email."
