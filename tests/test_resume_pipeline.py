from pipeline.resume_pipeline import ResumePipeline
from schemas.resume_schema import StructuredJD

jd = StructuredJD(
    job_id="1",
    title="AI Engineer",
    required_skills=["Python", "Machine Learning"],
)

pipeline = ResumePipeline()

result = pipeline.run(
    resume_path="data/resume.pdf",   # adjust path
    job_description=jd,
    output_directory="output",
)

print(result)