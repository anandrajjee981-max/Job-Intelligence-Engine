"""
Optimization Pipeline
=====================

Bridge between Job Intelligence and Resume Intelligence.
"""

from pathlib import Path

from pipeline.resume_pipeline import ResumePipeline


class OptimizationPipeline:

    def __init__(self):

        self.pipeline = ResumePipeline()

    def optimize(

        self,

        resume_path,

        structured_jd,

        output_directory="output",

    ):

        return self.pipeline.run(

            resume_path=resume_path,

            job_description=structured_jd,

            output_directory=Path(output_directory),

        )