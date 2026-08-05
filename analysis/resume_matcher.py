import json
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types

from schemas.job_schema import Job
from schemas.candidate_profile import ExtractedJobInfo, MatchResult

load_dotenv()  # reads .env file in the project root and loads GEMINI_API_KEY

client = genai.Client()  # reads GEMINI_API_KEY from environment automatically
MODEL = "gemini-2.5-flash"  # fast + cheap, good fit for extraction tasks

EXTRACTION_PROMPT = """You are a data extraction engine. Given a job description,
extract the required/preferred skills mentioned, and a recruiter/HR contact email
if one is mentioned. If no email is present, return null."""


def extract_job_info(description: str) -> ExtractedJobInfo:
    """Calls Gemini to pull skills + email out of a job description.
    Uses response_schema so Gemini returns valid JSON directly."""
    response = client.models.generate_content(
        model=MODEL,
        contents=f"{EXTRACTION_PROMPT}\n\nJob description:\n{description}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ExtractedJobInfo,
        ),
    )
    data = json.loads(response.text)
    return ExtractedJobInfo(**data)


def score_match(job: Job, extracted: ExtractedJobInfo, resume_skills: list[str]) -> MatchResult:
    """
    Simple overlap-based scoring — replace/merge with filtering/scorer.py
    logic if it already does weighted scoring.
    """
    resume_skills_lower = {s.lower().strip() for s in resume_skills}
    job_skills_lower = {s.lower().strip() for s in extracted.skills}

    matched = sorted(resume_skills_lower & job_skills_lower)
    missing = sorted(job_skills_lower - resume_skills_lower)

    total_required = len(job_skills_lower) or 1  # avoid division by zero
    score = round((len(matched) / total_required) * 100, 2)

    if score >= 70:
        verdict = "Strong Fit"
    elif score >= 40:
        verdict = "Partial Fit"
    else:
        verdict = "Not a Fit"

    return MatchResult(
        title=job.title,
        company=job.company,
        url=job.url,
        recruiter_email=extracted.recruiter_email,
        matched_skills=matched,
        missing_skills=missing,
        match_score=score,
        verdict=verdict,
    )


def process_job(job: Job, resume_skills: list[str]) -> MatchResult:
    """
    Extracts skills/email from one Job's description, fills in
    job.extracted_skills if it was empty (mutates the Job in place, since
    it came in empty from the scraper), and returns the match result.
    """
    extracted = extract_job_info(job.description)

    if not job.extracted_skills:
        job.extracted_skills = extracted.skills

    return score_match(job, extracted, resume_skills)


def run_pipeline(jobs: list[Job], resume_skills: list[str], output_path: Optional[str] = None) -> list[MatchResult]:
    """
    Full pipeline: process each Job -> return/save all match results.
    """
    results: list[MatchResult] = []

    for i, job in enumerate(jobs, start=1):
        if not job.description.strip():
            print(f"[{i}] Skipped — no description for '{job.title}'")
            continue
        try:
            result = process_job(job, resume_skills)
            print(f"[{i}] {result.verdict} ({result.match_score}%) — {job.title} @ {job.company}")
            results.append(result)
        except Exception as e:
            # don't let one bad job kill the whole pipeline
            print(f"[{i}] Skipped — extraction failed: {e}")

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump([r.model_dump() for r in results], f, indent=2, ensure_ascii=False)
        print(f"\nSaved {len(results)} results to {output_path}")

    return results


if __name__ == "__main__":
    # Standalone test for JUST the job-matching side.
    #   python -m analysis.resume_matcher path/to/resume.pdf
    #   python -m analysis.resume_matcher               # dummy resume text
    #
    # Skills always come from the candidate card (extracted from the resume
    # right here), never from a hardcoded list — keeps this in sync with
    # analysis/candidate_extractor.py.
    import sys

    from analysis.candidate_extractor import extract_candidate_card, process_resume
    from scraper.job_loader import load_jobs_from_json

    if len(sys.argv) > 1:
        card = process_resume(sys.argv[1], output_path="data/candidate_cards.json")
    else:
        print("No resume path given — using built-in dummy resume text.\n")
        DUMMY_RESUME_TEXT = """
        Anand Kumar. Skills: React, Node.js, Express, NestJS, TypeScript,
        PostgreSQL, MongoDB, Redux, Socket.io, Tailwind CSS.
        """
        card = extract_candidate_card(DUMMY_RESUME_TEXT)

    jobs = load_jobs_from_json("data/jd.json")

    run_pipeline(
        jobs=jobs,
        resume_skills=card.skills,
        output_path="data/match_results.json",
    )
