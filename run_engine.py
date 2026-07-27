import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from pipeline.scraping_pipeline import ScrapingPipeline

if __name__ == "__main__":

    queries = [

        "Machine Learning Engineer",

        # "Software Engineer",

        # "Data Scientist",

        # "Data Analyst",

        # "DevOps Engineer",

    ]

    pipeline = ScrapingPipeline()

    pipeline.run(
        queries=[
            "AI Engineer",
            # "Machine Learning Engineer",
            # "Data Scientist",
            # "Data Analyst",
            # "DevOps Engineer",
            ],
        resume_path="data/resume.pdf",
)