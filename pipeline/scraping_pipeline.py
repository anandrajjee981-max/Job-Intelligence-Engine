import json
import os

from dataclasses import asdict, is_dataclass
from datetime import datetime

from scraper.unified_scraper import UnifiedScraper

from preprocessing.cleaner import clean_job

from services.classification_service import ClassificationService

from storage.job_repository import JobRepository

from analysis.job_detail_extractor import JobDetailExtractor

from analysis.analyzer import JDAnalyzer

from pipeline.recruitment_pipeline import RecruitmentPipeline

from services.jd_analysis_adapter import JDAnalysisAdapter
import traceback



class ScrapingPipeline:

    def __init__(self):

        self.scraper = UnifiedScraper()

        self.classifier = ClassificationService()

        self.repository = JobRepository()

        self.detail_extractor = JobDetailExtractor()

        self.analyzer = JDAnalyzer()

        self.recruitment_pipeline = RecruitmentPipeline()

        self.jd_adapter = JDAnalysisAdapter()

        self.raw_data_directory = "data/raw"

        os.makedirs(

            self.raw_data_directory,

            exist_ok=True,

        )

    # ==========================================================
    # HELPERS
    # ==========================================================

    def _job_to_dict(self, job):

        if isinstance(job, dict):

            return job

        if is_dataclass(job):

            return asdict(job)

        return job.__dict__.copy()

    # ==========================================================
    # SAVE RAW DATA
    # ==========================================================

    def save_raw_jobs(

        self,

        jobs,

        query,

    ):

        safe_query = (

            query.lower()

            .replace(" ", "_")

            .replace("/", "_")

        )

        timestamp = datetime.now().strftime(

            "%Y%m%d_%H%M%S"

        )

        filename = f"{safe_query}_{timestamp}.json"

        filepath = os.path.join(

            self.raw_data_directory,

            filename,

        )

        raw_data = [

            self._job_to_dict(job)

            for job in jobs

        ]

        with open(

            filepath,

            "w",

            encoding="utf-8",

        ) as file:

            json.dump(

                raw_data,

                file,

                indent=4,

                ensure_ascii=False,

                default=str,

            )

        print(

            f"Raw Data Saved : {filepath}"

        )

        return filepath

    # ==========================================================
    # JOB DETAIL ENRICHMENT
    # ==========================================================

    def enrich_jobs(

        self,

        jobs,

    ):

        enriched_jobs = []

        enrichment_failures = 0

        for index, job in enumerate(

            jobs,

            start=1,

        ):

            try:

                enriched_job = self.detail_extractor.enrich(

                    job

                )

                enriched_jobs.append(

                    enriched_job

                )

            except Exception as error:

                enrichment_failures += 1

                print(

                    f"[Detail Extraction Warning] "

                    f"Job {index} failed: {error}"

                )

                enriched_jobs.append(

                    job

                )

        return (

            enriched_jobs,

            enrichment_failures,

        )

    # ==========================================================
    # JD ANALYSIS
    # ==========================================================

    def analyze_jobs(

        self,

        jobs,

    ):

        analyzed_jobs = []

        analysis_failures = 0

        for index, job in enumerate(

            jobs,

            start=1,

        ):

            try:

                analysis = self.analyzer.analyze(

                    job

                )

                job_data = self._job_to_dict(

                    job

                )

                job_data["analysis"] = analysis

                analyzed_jobs.append(

                    job_data

                )

            except Exception as error:

                analysis_failures += 1

                print(

                    f"[JD Analysis Warning] "

                    f"Job {index} failed: {error}"

                )

                job_data = self._job_to_dict(

                    job

                )

                job_data["analysis"] = {}

                analyzed_jobs.append(

                    job_data

                )

        return (

            analyzed_jobs,

            analysis_failures,

        )
        
        # ==========================================================
    # RUN SINGLE QUERY
    # ==========================================================

    def run_query(

        self,

        query,

        resume_path,

    ):

        print("\n" + "=" * 70)

        print(

            f"Searching : {query}"

        )

        print("=" * 70)

        # ==================================================
        # STEP 1 — SCRAPE RAW JOBS
        # ==================================================

        raw_jobs = self.scraper.scrape_jobs(

            query

        )

        print()

        print(

            f"Raw Jobs       : {len(raw_jobs)}"

        )

        # ==================================================
        # STEP 2 — SAVE RAW JOBS
        # ==================================================

        self.save_raw_jobs(

            raw_jobs,

            query,

        )

        # ==================================================
        # STEP 3 — CLEAN JOBS
        # ==================================================

        cleaned_jobs = [

            clean_job(job)

            for job in raw_jobs

        ]

        print(

            f"Cleaned Jobs   : {len(cleaned_jobs)}"

        )

        # ==================================================
        # STEP 4 — DETAIL EXTRACTION
        # ==================================================

        (

            enriched_jobs,

            enrichment_failures,

        ) = self.enrich_jobs(

            cleaned_jobs

        )

        print(

            f"Enriched Jobs  : {len(enriched_jobs)}"

        )

        print(

            f"Extract Fails  : {enrichment_failures}"

        )

        # ==================================================
        # STEP 5 — CLASSIFICATION
        # ==================================================

        classified_jobs = self.classifier.classify(

            enriched_jobs

        )

        print(

            f"Classified     : {len(classified_jobs)}"

        )

        # ==================================================
        # STEP 6 — JD ANALYSIS
        # ==================================================

        (

            analyzed_jobs,

            analysis_failures,

        ) = self.analyze_jobs(

            classified_jobs

        )

        analyzed_count = sum(

            1

            for job in analyzed_jobs

            if job.get("analysis")

        )

        print(

            f"Analyzed Jobs  : {analyzed_count}"

        )

        print(

            f"Analysis Fails : {analysis_failures}"

        )

        # ==================================================
        # STEP 7 — STORE JOBS
        # ==================================================

        storage_result = self.repository.save_jobs(

            analyzed_jobs

        )

        # ==================================================
        # STEP 8 — RESUME OPTIMIZATION
        # ==================================================

        resume_results = []

        optimization_failures = 0

        for job in analyzed_jobs[:1]:

            analysis = job.get("analysis")

            if not analysis:

                continue

            try:

                structured_jd = self.jd_adapter.adapt(

                    analysis

                )
                print("Calling recruitment pipeline...")
                pipeline_context = self.recruitment_pipeline.run(

                    resume_path=resume_path,

                    job_description=structured_jd,

                    output_directory="output",
                    raw_job=job,

                )

                resume_results.append(

                    pipeline_context

                )

            except Exception as error:

                optimization_failures += 1

                traceback.print_exc()
                raise

        print()

        print(

            f"Optimized Resumes : {len(resume_results)}"

        )

        print(

            f"Optimization Failures : {optimization_failures}"

        )

        # ==================================================
        # DATABASE STATS
        # ==================================================

        stats = self.repository.get_statistics()

        inserted = storage_result.get(

            "inserted",

            0,

        )

        updated = storage_result.get(

            "updated",

            0,

        )

        duplicates = storage_result.get(

            "duplicates",

            0,

        )

        print()

        print("-" * 70)

        print(

            f"Inserted       : {inserted}"

        )

        print(

            f"Updated        : {updated}"

        )

        print(

            f"Duplicates     : {duplicates}"

        )

        print(

            f"Database       : {stats['total_jobs']}"

        )

        print(

            f"DB Analyzed    : {stats.get('analyzed_jobs', 0)}"

        )

        print("-" * 70)

        print()

        return {

            "inserted": inserted,

            "updated": updated,

            "duplicates": duplicates,

            "analyzed": analyzed_count,

            "analysis_failures": analysis_failures,

            "optimized_resumes": len(resume_results),

            "optimization_failures": optimization_failures,

        }
        
        # ==========================================================
    # RUN COMPLETE SCRAPING SESSION
    # ==========================================================

    def run(

        self,

        queries,

        resume_path,

    ):

        total_inserted = 0

        total_updated = 0

        total_duplicates = 0

        total_analyzed = 0

        total_analysis_failures = 0

        total_optimized = 0

        total_optimization_failures = 0

        failed_queries = 0

        for query in queries:

            try:

                result = self.run_query(

                    query=query,

                    resume_path=resume_path,

                )

                total_inserted += result.get(

                    "inserted",

                    0,

                )

                total_updated += result.get(

                    "updated",

                    0,

                )

                total_duplicates += result.get(

                    "duplicates",

                    0,

                )

                total_analyzed += result.get(

                    "analyzed",

                    0,

                )

                total_analysis_failures += result.get(

                    "analysis_failures",

                    0,

                )

                total_optimized += result.get(

                    "optimized_resumes",

                    0,

                )

                total_optimization_failures += result.get(

                    "optimization_failures",

                    0,

                )

            except Exception as error:

                failed_queries += 1

                print()

                print(

                    f"[Pipeline Error] "

                    f"Query '{query}' failed: "

                    f"{error}"

                )

                print(

                    "Continuing with next query..."

                )

                print()

        # ==================================================
        # SESSION SUMMARY
        # ==================================================

        print("\n" + "=" * 70)

        print(

            "SCRAPING SESSION COMPLETED"

        )

        print("=" * 70)

        print(

            f"Inserted               : {total_inserted}"

        )

        print(

            f"Updated                : {total_updated}"

        )

        print(

            f"Duplicates             : {total_duplicates}"

        )

        print(

            f"Analyzed Jobs          : {total_analyzed}"

        )

        print(

            f"Analysis Failures      : {total_analysis_failures}"

        )

        print(

            f"Optimized Resumes      : {total_optimized}"

        )

        print(

            f"Optimization Failures  : {total_optimization_failures}"

        )

        print(

            f"Failed Queries         : {failed_queries}"

        )

        print("=" * 70)

        return {

            "inserted": total_inserted,

            "updated": total_updated,

            "duplicates": total_duplicates,

            "analyzed": total_analyzed,

            "analysis_failures": total_analysis_failures,

            "optimized_resumes": total_optimized,

            "optimization_failures": total_optimization_failures,

            "failed_queries": failed_queries,

        }