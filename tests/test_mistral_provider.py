import os
import sys
import pytest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput
from services.outreach.providers.mistral_provider import MistralProvider

def test_mistral_provider_initialization():
    with patch("services.outreach.providers.mistral_provider.Mistral") as MockMistral:
        provider = MistralProvider(api_key="fake_key", model="mistral-small-latest", temperature=0.5)
        MockMistral.assert_called_once_with(api_key="fake_key")
        assert provider.model == "mistral-small-latest"
        assert provider.temperature == 0.5
        assert provider.client is not None

def test_mistral_provider_generate_success():
    with patch("services.outreach.providers.mistral_provider.Mistral") as MockMistral:
        provider = MistralProvider(api_key="fake_key")
        
        input_data = OutreachInput(
            job_id=999,
            job_title="Software Engineer",
            company_name="Tech Corp",
            recruiter_name="John",
            recruiter_email="john@techcorp.com"
        )
        
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "SUBJECT: Hello Software Engineer\nBODY:\nThis is a mock body."
        
        provider.client.chat.complete = MagicMock(return_value=mock_response)
        
        result = provider.generate(input_data, prompt="Test prompt")
        
        assert result.job_id == 999
        assert result.provider_used == "mistral"
        assert result.subject == "Hello Software Engineer"
        assert result.body == "This is a mock body."
        assert result.to_name == "John"
        assert result.to_email == "john@techcorp.com"
        assert result.generated_at is not None
        provider.client.chat.complete.assert_called_once()

def test_mistral_provider_generate_malformed_raises_exception():
    provider = MistralProvider(api_key="fake_key")
    
    input_data = OutreachInput(job_id=999, job_title="Dev", company_name="Tech")
    
    mock_response = MagicMock()
    mock_message = MagicMock()
    mock_message.content = "Hello, this is just text."
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_response.choices = [mock_choice]
    
    provider.client.chat.complete = MagicMock(return_value=mock_response)
    
    from services.outreach.exceptions import EmailResponseParseError
    with pytest.raises(EmailResponseParseError):
        provider.generate(input_data, prompt="Test prompt")

def test_mistral_provider_generate_exception():
    with patch("services.outreach.providers.mistral_provider.Mistral") as MockMistral:
        provider = MistralProvider(api_key="fake_key")
        input_data = OutreachInput(job_id=999, job_title="Dev", company_name="Tech")
        
        provider.client.chat.complete = MagicMock(side_effect=Exception("API Error"))
        
        with pytest.raises(Exception, match="API Error"):
            provider.generate(input_data, prompt="Test prompt")

if __name__ == "__main__":
    pytest.main(["-v", __file__])
