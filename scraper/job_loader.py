import json
from pathlib import Path

from schemas.job_schema import Job


def load_jobs_from_json(path: str = "data/jd.json") -> list[Job]:
    """Reads jd.json and returns a list of Job objects.

    Skips malformed entries instead of crashing the whole load, and prints
    a warning so bad data in jd.json is easy to spot.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"jd.json not found at: {file_path.resolve()}")

    with open(file_path, "r", encoding="utf-8") as f:
        raw_jobs = json.load(f)

    jobs: list[Job] = []
    for i, entry in enumerate(raw_jobs, start=1):
        try:
            jobs.append(
                Job(
                    title=entry["title"],
                    company=entry["company"],
                    location=entry.get("location", ""),
                    description=entry.get("description", ""),
                    source=entry.get("source", ""),
                    url=entry["url"],
                    posted_date=entry.get("posted_date", ""),
                    role_predictions=entry.get("role_predictions", []),
                    extracted_skills=entry.get("extracted_skills", []),
                    relevance_scores=entry.get("relevance_scores", {}),
                )
            )
        except KeyError as e:
            print(f"[job_loader] Skipped entry {i} in {path} — missing field: {e}")

    return jobs


if __name__ == "__main__":
    jobs = load_jobs_from_json("data/jd.json")
    print(f"Loaded {len(jobs)} jobs from jd.json:")
    for job in jobs:
        print(f"  - {job.title} @ {job.company}")
