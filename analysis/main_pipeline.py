import sys

from analysis.candidate_extractor import process_resume
from analysis.resume_matcher import run_pipeline
from scraper.job_loader import load_jobs_from_json

DEFAULT_RESUME_PATH = "data/resume.pdf"  # used only if no path is passed on the command line


def main():
    resume_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_RESUME_PATH

    print("=== Step 1: Extracting candidate card from resume ===")
    card = process_resume(resume_path, output_path="data/candidate_cards.json")
    print(f"Candidate: {card.name} | Skills found: {card.skills}")

    print("\n=== Step 2: Loading jobs from jd.json ===")
    jobs = load_jobs_from_json("data/jd.json")

    print("\n=== Step 3: Matching jobs against the resume's own extracted skills ===")
    run_pipeline(jobs=jobs, resume_skills=card.skills, output_path="data/match_results.json")

    print("\nDone. Check data/match_results.json and data/candidate_cards.json")


if __name__ == "__main__":
    main()
