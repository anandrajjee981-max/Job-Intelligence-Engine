import os
import sys

# Ensure project root is in Python path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from schemas.outreach_schema import OutreachInput
from services.outreach.prompt_builder import PromptBuilder
from services.outreach.providers.gemini_provider import GeminiProvider
from services.outreach.providers.mistral_provider import MistralProvider

def get_test_input() -> OutreachInput:
    """Returns a safe, synthetic OutreachInput for smoke testing."""
    return OutreachInput(
        # The schema expects job_id as an integer currently
        job_id=999999,
        job_title="Backend Developer",
        company_name="Example Technologies",
        skills=["Python", "FastAPI", "REST APIs"],
        recruiter_name="Hiring Manager",
        recruiter_email="test@example.com",
        job_description=None,
        application_url=None
    )

def test_gemini(input_data: OutreachInput, prompt: str):
    print("\n" + "="*50)
    print("PHASE: GEMINI LIVE TEST")
    print("="*50)
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "dummy_key_for_testing":
        print("SKIPPED: GEMINI_API_KEY is not set.")
        return
        
    try:
        print("Initializing GeminiProvider...")
        provider = GeminiProvider(api_key=api_key)
        
        print("Calling real Gemini API (this may take a few seconds)...")
        result = provider.generate(input_data, prompt)
        
        print("\nSUCCESS: Gemini API responded correctly.")
        print("-" * 30)
        print(f"Provider Used : {result.provider_used}")
        print(f"Schema Valid  : {result.job_id == input_data.job_id}")
        print(f"Subject       : {result.subject}")
        print("-" * 30)
        print("Body Sample (First 200 chars):")
        print(result.body[:200] + "...")
        print("-" * 30)
        
    except Exception as e:
        print(f"\nERROR during Gemini generation:\n{str(e)}")

def test_mistral(input_data: OutreachInput, prompt: str):
    print("\n" + "="*50)
    print("PHASE: MISTRAL LIVE TEST")
    print("="*50)
    
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key or api_key == "dummy_key_for_testing":
        print("SKIPPED: MISTRAL_API_KEY is not set.")
        return
        
    try:
        print("Initializing MistralProvider...")
        provider = MistralProvider(api_key=api_key)
        
        print("Calling real Mistral API (this may take a few seconds)...")
        result = provider.generate(input_data, prompt)
        
        print("\nSUCCESS: Mistral API responded correctly.")
        print("-" * 30)
        print(f"Provider Used : {result.provider_used}")
        print(f"Schema Valid  : {result.job_id == input_data.job_id}")
        print(f"Subject       : {result.subject}")
        print("-" * 30)
        print("Body Sample (First 200 chars):")
        print(result.body[:200] + "...")
        print("-" * 30)
        
    except Exception as e:
        print(f"\nERROR during Mistral generation:\n{str(e)}")

def main():
    print("Starting Controlled Live API Smoke Test...")
    
    # Using a string fails schema validation if job_id requires an int
    # Ensure it works with the current schema
    input_data = get_test_input()
    
    print("\nBuilding Prompt using PromptBuilder...")
    prompt_builder = PromptBuilder()
    prompt = prompt_builder.build(input_data)
    
    # Test Providers Independently
    test_gemini(input_data, prompt)
    test_mistral(input_data, prompt)
    
    print("\nLive Smoke Test Complete.")

if __name__ == "__main__":
    main()
