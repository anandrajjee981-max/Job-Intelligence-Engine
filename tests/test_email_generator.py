import os
import sys
import pytest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput, GeneratedEmail
from services.outreach.email_generator import EmailGenerator
from services.outreach.exceptions import EmailGenerationError

@pytest.fixture
def input_data():
    return OutreachInput(
        job_id=101,
        job_title="Software Engineer",
        company_name="Tech Corp"
    )

@pytest.fixture
def mock_gemini_email():
    return GeneratedEmail(
        job_id=101,
        provider_used="gemini",
        subject="Gemini Subject",
        body="Gemini Body",
        generated_at="2026-07-09T10:00:00Z"
    )

@pytest.fixture
def mock_mistral_email():
    return GeneratedEmail(
        job_id=101,
        provider_used="mistral",
        subject="Mistral Subject",
        body="Mistral Body",
        generated_at="2026-07-09T10:00:00Z"
    )

def test_email_generator_initialization():
    with patch.dict(os.environ, {"GEMINI_API_KEY": "test_key", "MISTRAL_API_KEY": "test_key2"}):
        generator = EmailGenerator(primary_provider="gemini", fallback_provider="mistral")
        assert generator.primary_provider_name == "gemini"
        assert generator.fallback_provider_name == "mistral"

def test_email_generator_unknown_primary_provider():
    with pytest.raises(ValueError, match="Unknown primary provider"):
        EmailGenerator(primary_provider="unknown")

def test_email_generator_unknown_fallback_provider():
    with pytest.raises(ValueError, match="Unknown fallback provider"):
        EmailGenerator(primary_provider="gemini", fallback_provider="unknown")

@patch("services.outreach.providers.gemini_provider.GeminiProvider.generate")
@patch("services.outreach.providers.mistral_provider.MistralProvider.generate")
def test_primary_gemini_succeeds(mock_mistral_generate, mock_gemini_generate, input_data, mock_gemini_email):
    mock_gemini_generate.return_value = mock_gemini_email
    
    generator = EmailGenerator(primary_provider="gemini", fallback_provider="mistral")
    result = generator.generate(input_data)
    
    assert result == mock_gemini_email
    assert result.provider_used == "gemini"
    mock_gemini_generate.assert_called_once()
    mock_mistral_generate.assert_not_called()
    assert "mistral" not in generator._providers_cache  # Lazy init

@patch("services.outreach.providers.gemini_provider.GeminiProvider.generate")
@patch("services.outreach.providers.mistral_provider.MistralProvider.generate")
def test_primary_gemini_fails_mistral_succeeds(mock_mistral_generate, mock_gemini_generate, input_data, mock_mistral_email):
    mock_gemini_generate.side_effect = Exception("Gemini API Error")
    mock_mistral_generate.return_value = mock_mistral_email
    
    generator = EmailGenerator(primary_provider="gemini", fallback_provider="mistral")
    result = generator.generate(input_data)
    
    assert result == mock_mistral_email
    assert result.provider_used == "mistral"
    mock_gemini_generate.assert_called_once()
    mock_mistral_generate.assert_called_once()
    
    # Verify same prompt passed
    gemini_prompt = mock_gemini_generate.call_args[0][1]
    mistral_prompt = mock_mistral_generate.call_args[0][1]
    assert gemini_prompt == mistral_prompt

@patch("services.outreach.providers.gemini_provider.GeminiProvider.generate")
def test_primary_fails_no_fallback(mock_gemini_generate, input_data):
    mock_gemini_generate.side_effect = Exception("Gemini API Error")
    
    generator = EmailGenerator(primary_provider="gemini", fallback_provider=None)
    
    with pytest.raises(EmailGenerationError, match="Primary provider gemini failed and no fallback is configured"):
        generator.generate(input_data)

@patch("services.outreach.providers.gemini_provider.GeminiProvider.generate")
@patch("services.outreach.providers.mistral_provider.MistralProvider.generate")
def test_primary_fails_mistral_fails(mock_mistral_generate, mock_gemini_generate, input_data):
    mock_gemini_generate.side_effect = Exception("Gemini Error")
    mock_mistral_generate.side_effect = Exception("Mistral Error")
    
    generator = EmailGenerator(primary_provider="gemini", fallback_provider="mistral")
    
    with pytest.raises(EmailGenerationError, match="Both primary \\(gemini\\) and fallback \\(mistral\\) providers failed"):
        generator.generate(input_data)

@patch("services.outreach.providers.mistral_provider.MistralProvider.generate")
@patch("services.outreach.providers.gemini_provider.GeminiProvider.generate")
def test_primary_mistral_fails_gemini_succeeds(mock_gemini_generate, mock_mistral_generate, input_data, mock_gemini_email):
    mock_mistral_generate.side_effect = Exception("Mistral Error")
    mock_gemini_generate.return_value = mock_gemini_email
    
    generator = EmailGenerator(primary_provider="mistral", fallback_provider="gemini")
    result = generator.generate(input_data)
    
    assert result == mock_gemini_email
    assert result.provider_used == "gemini"
    mock_mistral_generate.assert_called_once()
    mock_gemini_generate.assert_called_once()

@patch("services.outreach.providers.gemini_provider.GeminiProvider.generate")
@patch("services.outreach.email_generator.EmailGenerator._get_provider_instance")
def test_missing_fallback_credentials_do_not_interfere_with_primary_success(mock_get_provider, mock_gemini_generate, input_data, mock_gemini_email):
    # This test verifies lazy initialization
    
    # We patch _get_provider_instance so we can simulate Mistral failing completely during lazy init.
    # We let it instantiate Gemini normally, but raise exception for Mistral.
    from services.outreach.providers.gemini_provider import GeminiProvider
    dummy_gemini = GeminiProvider(api_key="dummy")
    dummy_gemini.generate = mock_gemini_generate
    mock_gemini_generate.return_value = mock_gemini_email
    
    def mock_get(provider_name):
        if provider_name == "gemini":
            return dummy_gemini
        raise Exception("Missing Mistral API Key")
        
    mock_get_provider.side_effect = mock_get
    
    generator = EmailGenerator(primary_provider="gemini", fallback_provider="mistral")
    result = generator.generate(input_data)
    
    assert result == mock_gemini_email
    mock_gemini_generate.assert_called_once()
    
    assert mock_get_provider.call_count == 1
    assert mock_get_provider.call_args[0][0] == "gemini"

@patch("services.outreach.providers.gemini_provider.GeminiProvider.generate")
@patch("services.outreach.providers.mistral_provider.MistralProvider.generate")
def test_primary_parsing_failure_triggers_fallback(mock_mistral_generate, mock_gemini_generate, input_data, mock_mistral_email):
    from services.outreach.exceptions import EmailResponseParseError
    mock_gemini_generate.side_effect = EmailResponseParseError("Malformed output")
    mock_mistral_generate.return_value = mock_mistral_email
    
    generator = EmailGenerator(primary_provider="gemini", fallback_provider="mistral")
    result = generator.generate(input_data)
    
    assert result == mock_mistral_email
    assert result.provider_used == "mistral"
    mock_gemini_generate.assert_called_once()
    mock_mistral_generate.assert_called_once()

if __name__ == "__main__":
    pytest.main(["-v", __file__])
