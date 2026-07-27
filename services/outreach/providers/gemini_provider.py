import os
import sys
import datetime
from google import genai
from google.genai import types

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput, GeneratedEmail
from services.outreach.providers.base_provider import BaseEmailProvider
from utils.logger import JobLogger

class GeminiProvider(BaseEmailProvider):
    def __init__(self, api_key: str, model: str = None, temperature: float = 0.7):
        self.client = genai.Client(api_key=api_key)
        self.model = os.environ.get("GEMINI_MODEL") or model or "gemini-2.5-flash"
        self.temperature = temperature
        self.logger = JobLogger.get_logger()

    def generate(self, input_data: OutreachInput, prompt: str) -> GeneratedEmail:
        self.logger.info(f"Generating email via Gemini for Job ID: {input_data.job_id}")
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=self.temperature
                )
            )
            
            from services.outreach.response_parser import EmailResponseParser
            output_text = response.text
            subject, body = EmailResponseParser.parse(output_text)
            
            return GeneratedEmail(
                job_id=input_data.job_id,
                provider_used="gemini",
                subject=subject,
                body=body,
                to_email=input_data.recruiter_email,
                to_name=input_data.recruiter_name,
                resume_pdf_path=getattr(input_data, 'resume_pdf_path', None),
                generated_at=datetime.datetime.now(datetime.UTC).isoformat().replace("+00:00", "Z")
            )
        except Exception as e:
            self.logger.error(f"Gemini generation failed: {str(e)}")
            raise e
