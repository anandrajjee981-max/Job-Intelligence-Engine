import os
import sys

# Ensure root is visible
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from schemas.outreach_schema import OutreachInput

class PromptBuilder:
    def build(self, input_data: OutreachInput) -> str:
        prompt_parts = [
            "You are an expert career coach and professional copywriter.",
            "Your task is to generate a highly personalized, natural-sounding cold email for a job application.",
            "CRITICAL DIVERSITY INSTRUCTION: Never use generic templates. No two generated emails should look identical. Vary sentence structures, openings, and transitions.",
            "Do not sound AI-generated.",
            "",
            "### Candidate Information"
        ]

        if input_data.candidate_name:
            prompt_parts.append(f"Name: {input_data.candidate_name}")
            
        if input_data.candidate_strengths:
            prompt_parts.append(f"Strengths: {', '.join(input_data.candidate_strengths)}")
            
        if input_data.projects:
            prompt_parts.append(f"Projects: {', '.join(input_data.projects)}")

        prompt_parts.extend([
            "",
            "### Target Job Information",
            f"Job Title: {input_data.job_title}",
            f"Company: {input_data.company_name}"
        ])
        
        if input_data.recruiter_name:
            prompt_parts.append(f"Recruiter Name: {input_data.recruiter_name}")
            greeting_instruction = f"Address the email directly to {input_data.recruiter_name}."
        else:
            greeting_instruction = f"Address the email professionally to the {input_data.company_name} Hiring Team (do not use generic 'Dear Hiring Manager')."

        # Handle ATS Score & Tone
        ats_score = getattr(input_data, "ats_score", None)
        ats_instruction = ""
        if ats_score is not None:
            if ats_score >= 70:
                ats_instruction = "TONE: Confident. The candidate is a strong fit. Emphasize their direct match to the requirements."
            elif ats_score >= 40:
                ats_instruction = "TONE: Balanced. The candidate is a partial fit. Highlight core matching skills and willingness to learn or bridge the gap."
            else:
                ats_instruction = "TONE: Humble but positive. The candidate is not an exact fit. Highlight transferable skills, enthusiasm, and specific candidate strengths."
        else:
            ats_instruction = "TONE: Professional and balanced."

        prompt_parts.append("")
        prompt_parts.append(ats_instruction)
        prompt_parts.append("")

        # Handle Skills & Matched Skills
        if getattr(input_data, "matched_skills", None):
            matched_skills_str = ", ".join(input_data.matched_skills)
            prompt_parts.append(f"Candidate's Matched Skills: {matched_skills_str}")
            skills_instruction = "Naturally weave the matched skills into the narrative to prove capability."
        else:
            skills_instruction = "Focus on the candidate's general strengths and projects to demonstrate capability."

        if getattr(input_data, "missing_skills", None) and ats_score is not None and ats_score < 70:
            missing_skills_str = ", ".join(input_data.missing_skills)
            prompt_parts.append(f"Missing Job Requirements: {missing_skills_str}")
            skills_instruction += " Address the missing skills positively by demonstrating quick learning ability or related experience from projects."

        if input_data.job_description:
            prompt_parts.append("Job Description:")
            prompt_parts.append(input_data.job_description)

        prompt_parts.extend([
            "",
            "### Instructions",
            "- Create a unique, professional subject line.",
            f"- {greeting_instruction}",
            "- Start with a compelling opening paragraph tailored to the company or role (do NOT repeat the same introduction for every company).",
            f"- {skills_instruction}",
            "- Mention relevant projects if they demonstrate capability for this specific role.",
            "- Include a professional closing and a call to action.",
            "- Provide a professional signature.",
            "- CRITICAL: Avoid inventing candidate experience, qualifications, achievements, education, or skills. Only use the provided information.",
            "- Avoid markdown formatting (no bold, italics, etc.).",
            "",
            "### Output Format Requirements",
            "Return output in the following exactly parseable format:",
            "SUBJECT: <generated subject>",
            "",
            "BODY:",
            "<generated email body>"
        ])
        
        return "\n".join(prompt_parts)
