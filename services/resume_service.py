"""
Resume Service
==============

Primary business service for the Resume Intelligence Engine.

Responsibilities
----------------
1. Parse the uploaded resume
2. Parse / normalize the Job Description
3. Match resume against the JD
4. Generate ATS analysis
5. Produce optimization recommendations
6. Rewrite the resume using the LLM
7. Render the optimized resume
8. Validate the generated resume
"""

from __future__ import annotations

from pathlib import Path
from services.resume_matcher import ResumeMatcher
from services.ats_analyzer import ATSAnalyzer
from services.resume_optimizer import ResumeOptimizer
from services.resume_rewriter import ResumeRewriter
from services.resume_renderer import ResumeRenderer
from services.resume_validation_service import ResumeValidationService
from services.render_model_adapter import RenderModelAdapter
from llm.gemini_resume_client import GeminiResumeClient
from schemas.resume_rewrite_request import ResumeRewriteRequest
from schemas.resume_schema import (
    StructuredResume,
    StructuredJD,
)
from resume.parser.parser import parse_resume
from services.resume_parser_adapter import ResumeParserAdapter
from schemas.resume_service_result import ResumeServiceResult


class ResumeService:
    """
    Main Resume Intelligence service.

    This class coordinates the complete workflow while
    delegating actual work to specialized modules.
    """

    def __init__(self):

        

        self.matcher = ResumeMatcher()

        self.ats = ATSAnalyzer()

        self.optimizer = ResumeOptimizer()

        self.gemini_client = GeminiResumeClient()

        self.rewriter = ResumeRewriter(
            self.gemini_client,
      )
        self.render_adapter = RenderModelAdapter()
        self.renderer = ResumeRenderer()
        self.parser_adapter = ResumeParserAdapter()
        self.validator = ResumeValidationService()

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------

    def process(
        self,
        resume_path: str | Path,
        job_description: StructuredJD,
        output_directory: str | Path,
    ) -> ResumeServiceResult:
        """
        Execute the complete resume optimization workflow.
        """

        output_directory = Path(output_directory)

        output_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        # =====================================================
        # Step 1
        # Parse Resume
        # =====================================================
        print("Step 1: Parse Resume")
        parsed_resume_schema = parse_resume(
            resume_path,
        )

        parsed_resume: StructuredResume = self.parser_adapter.adapt(
            parsed_resume_schema,
        )

        # =====================================================
        # Step 2
        # Resume Matching
        # =====================================================
        print("Step 2: Resume Matching")
        match_result = self.matcher.match(
            parsed_resume,
            job_description,
        )

        # =====================================================
        # Step 3
        # ATS Analysis
        # =====================================================
        print("Step 3: ATS")
        ats_report = self.ats.analyze(
            parsed_resume,
            job_description,
            match_result,
        )

        # =====================================================
        # Step 4
        # Optimization Recommendations
        # =====================================================
        print("Step 4: Optimization")
        optimization = self.optimizer.optimize(
            parsed_resume,
            job_description,
            match_result,
            ats_report,
        )

        # =====================================================
        # Step 5
        # AI Rewrite
        # =====================================================
        print("Step 5: AI Rewrite")
        rewrite_request = ResumeRewriteRequest(
            resume=parsed_resume,
            jd=job_description,
            match_result=match_result,
            ats_report=ats_report,
            optimization=optimization,
        )

        optimized_resume = self.rewriter.rewrite(
            rewrite_request
        )

        # =====================================================
        # Step 6
        # Render Model
        # =====================================================
        print("Step 6: Render Model")
        render_model = self.render_adapter.adapt(
            optimized_resume
        )

        # =====================================================
        # Step 7
        # Render Documents
        # =====================================================
        print("Step 7: Render Documents")
        docx_path = output_directory / "optimized_resume.docx"
        pdf_path = output_directory / "optimized_resume.pdf"
        html_path = output_directory / "optimized_resume.html"

        self.renderer.render_docx(render_model, docx_path)
        self.renderer.render_pdf(render_model, pdf_path)
        self.renderer.render_html(render_model, html_path)

        # =====================================================
        # Step 8
        # Validate
        # =====================================================
        validation = self.validator.validate(
            original=parsed_resume,
            optimized=optimized_resume,
            jd=job_description,
       )

        # =====================================================
        # Final Result
        # =====================================================

        return ResumeServiceResult(

            parsed_resume=parsed_resume,

            job_description=job_description,

            match_result=match_result,

            ats_report=ats_report,

            optimization=optimization,

            optimized_resume=optimized_resume,

            validation=validation,

            docx_path=docx_path,

            pdf_path=pdf_path,

            html_path=html_path,
        )