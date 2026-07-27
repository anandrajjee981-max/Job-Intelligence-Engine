import os
import sys
import datetime
from mistralai.client import Mistral

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput, GeneratedEmail
from services.outreach.providers.base_provider import BaseEmailProvider
from utils.logger import JobLogger

class MistralProvider(BaseEmailProvider):
    def __init__(self, api_key: str, model: str = "mistral-small-latest", temperature: float = 0.7):
        self.client = Mistral(api_key=api_key)
        self.model = model
        self.temperature = temperature
        self.logger = JobLogger.get_logger()

    def generate(self, input_data: OutreachInput, prompt: str) -> GeneratedEmail:
        self.logger.info(f"Generating email via Mistral for Job ID: {input_data.job_id}")
        
        try:
            response = self.client.chat.complete(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                temperature=self.temperature
            )
            
            from services.outreach.response_parser import EmailResponseParser
            output_text = response.choices[0].message.content
            subject, body = EmailResponseParser.parse(output_text)
            
            return GeneratedEmail(
                job_id=input_data.job_id,
                provider_used="mistral",
                subject=subject,
                body=body,
                to_email=input_data.recruiter_email,
                to_name=input_data.recruiter_name,
                resume_pdf_path=getattr(input_data, 'resume_pdf_path', None),
                generated_at=datetime.datetime.now(datetime.UTC).isoformat().replace("+00:00", "Z")
            )
        except Exception as e:
            self.logger.error(f"Mistral generation failed: {str(e)}")
            raise e
