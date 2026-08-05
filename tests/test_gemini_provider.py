import os
import sys
import pytest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput
from services.outreach.providers.gemini_provider import GeminiProvider

def test_gemini_provider_initialization():
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("GEMINI_MODEL", None)
        provider = GeminiProvider(api_key="fake_key", model="gemini-2.5-flash", temperature=0.5)
        assert provider.model == "gemini-2.5-flash"
        assert provider.temperature == 0.5
        assert provider.client is not None

def test_gemini_provider_explicit_model_param_respected():
    """When GEMINI_MODEL env var is NOT set, the explicit model param is used."""
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("GEMINI_MODEL", None)
        provider = GeminiProvider(api_key="fake_key", model="gemini-custom-model")
        assert provider.model == "gemini-custom-model"

def test_gemini_provider_env_var_overrides_model_param():
    """GEMINI_MODEL env var takes priority over the explicit model param."""
    with patch.dict(os.environ, {"GEMINI_MODEL": "gemini-env-override"}):
        provider = GeminiProvider(api_key="fake_key", model="gemini-config-value")
        assert provider.model == "gemini-env-override"

def test_gemini_provider_default_model_when_no_config():
    """When neither env var nor explicit param is set, the hardcoded default is used."""
    with patch.dict(os.environ, {}, clear=False):
        os.environ.pop("GEMINI_MODEL", None)
        provider = GeminiProvider(api_key="fake_key")
        assert provider.model == "gemini-2.5-flash"

def test_gemini_provider_generate_success():
    provider = GeminiProvider(api_key="fake_key")
    
    input_data = OutreachInput(
        job_id=999,
        job_title="Software Engineer",
        company_name="Tech Corp"
    )
    
    mock_response = MagicMock()
    mock_response.text = "SUBJECT: Hello Software Engineer\nBODY:\nThis is a mock body."
    
    # Mock the client.models.generate_content
    provider.client.models.generate_content = MagicMock(return_value=mock_response)
    
    result = provider.generate(input_data, prompt="Test prompt")
    
    assert result.job_id == 999
    assert result.provider_used == "gemini"
    assert result.subject == "Hello Software Engineer"
    assert result.body == "This is a mock body."
    assert result.generated_at is not None

def test_gemini_provider_generate_malformed_raises_exception():
    provider = GeminiProvider(api_key="fake_key")
    
    input_data = OutreachInput(job_id=999, job_title="Dev", company_name="Tech")
    
    mock_response = MagicMock()
    # No SUBJECT/BODY tags
    mock_response.text = "Hello, this is just text."
    
    provider.client.models.generate_content = MagicMock(return_value=mock_response)
    
    from services.outreach.exceptions import EmailResponseParseError
    with pytest.raises(EmailResponseParseError):
        provider.generate(input_data, prompt="Test prompt")

def test_gemini_provider_generate_exception():
    provider = GeminiProvider(api_key="fake_key")
    input_data = OutreachInput(job_id=999, job_title="Dev", company_name="Tech")
    
    provider.client.models.generate_content = MagicMock(side_effect=Exception("API Error"))
    
    with pytest.raises(Exception, match="API Error"):
        provider.generate(input_data, prompt="Test prompt")

if __name__ == "__main__":
    pytest.main(["-v", __file__])

