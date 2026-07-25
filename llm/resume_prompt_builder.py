"""
Prompt Builder for the Resume Rewriter.

Responsible only for creating prompts.
No API calls.
No JSON parsing.
"""

from __future__ import annotations

import json

from schemas.resume_rewrite_request import ResumeRewriteRequest


SYSTEM_PROMPT = """
You are an expert ATS Resume Consultant.

Your task is to rewrite a resume to maximize ATS compatibility
for the supplied Job Description.

Rules:

- Never fabricate experience.
- Never fabricate companies.
- Never fabricate projects.
- Never fabricate education.
- Never fabricate certifications.
- Never change employment dates.
- Preserve factual information.
- Improve wording.
- Improve action verbs.
- Improve keyword coverage.
- Improve readability.

Return VALID JSON only.

No markdown.
No explanations.
"""


class ResumePromptBuilder:

    def build(
        self,
        request: ResumeRewriteRequest,
    ) -> str:

        resume = request.resume.model_dump()

        jd = request.jd.model_dump()

        match = request.match_result.model_dump()

        ats = request.ats_report.model_dump()

        optimization = request.optimization.model_dump()

        return f"""
{SYSTEM_PROMPT}

==========================
RESUME
==========================

{json.dumps(resume, indent=2)}

==========================
JOB DESCRIPTION
==========================

{json.dumps(jd, indent=2)}

==========================
MATCH RESULT
==========================

{json.dumps(match, indent=2)}

==========================
ATS REPORT
==========================

{json.dumps(ats, indent=2)}

==========================
OPTIMIZATION
==========================

{json.dumps(optimization, indent=2)}

==========================
OUTPUT FORMAT
==========================

{{
  "summary": "...",
  "skills": [],
  "tools_technologies": [],
  "experience": [
    {{
      "title": "",
      "company": "",
      "start_date": "",
      "end_date": "",
      "bullets": []
    }}
  ],
  "projects": [
    {{
      "title": "",
      "description": "",
      "technologies": []
    }}
  ],
  "education": [
    {{
      "institution": "",
      "degree": "",
      "start_year": "",
      "end_year": "",
      "grade": ""
    }}
  ],
  "certifications": [],
  "rewritten_sections": [],
  "optimization_notes": []
}}

Return ONLY JSON.
"""