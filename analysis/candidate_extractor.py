import json
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from schemas.candidate_profile import CandidateCard

load_dotenv()

client = genai.Client()
MODEL = "gemini-2.5-flash"

CANDIDATE_EXTRACTION_PROMPT = """You are a resume parsing engine. Given the raw
text of a resume, extract:
- the candidate's full name
- their technical skills, as a flat list
- notable projects, each as a short name or one-line description
- exactly 5 concise strength points about the candidate, inferred from the
  resume content (e.g. project depth, tech breadth, consistency, initiative)

Return valid JSON matching the schema. Do not invent a name or skills that
aren't supported by the resume text."""


def extract_pdf_text(file_path: str) -> str:
    """Pulls raw text out of a resume PDF using pypdf."""
    from pypdf import PdfReader

    reader = PdfReader(file_path)
    pages_text = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages_text).strip()


def extract_docx_text(file_path: str) -> str:
    """Pulls raw text out of a resume .docx using python-docx (paragraphs + tables)."""
    import docx

    doc = docx.Document(file_path)
    parts = [p.text for p in doc.paragraphs if p.text.strip()]

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    parts.append(cell.text.strip())

    return "\n".join(parts).strip()


def extract_html_text(file_path: str) -> str:
    """Pulls visible text out of a resume .html file using BeautifulSoup."""
    from bs4 import BeautifulSoup

    with open(file_path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    for tag in soup(["script", "style"]):
        tag.decompose()

    return soup.get_text(separator="\n", strip=True)


def extract_resume_text(file_path: str) -> str:
    """Dispatches to the right extractor based on file extension.
    Supports .pdf, .docx, and .html/.htm resumes."""
    suffix = Path(file_path).suffix.lower()

    if suffix == ".pdf":
        return extract_pdf_text(file_path)
    elif suffix == ".docx":
        return extract_docx_text(file_path)
    elif suffix in (".html", ".htm"):
        return extract_html_text(file_path)
    else:
        raise ValueError(f"Unsupported resume format: '{suffix}'. Use .pdf, .docx, or .html")


def extract_candidate_card(resume_text: str) -> CandidateCard:
    """Calls Gemini to turn resume text into a structured CandidateCard."""
    response = client.models.generate_content(
        model=MODEL,
        contents=f"{CANDIDATE_EXTRACTION_PROMPT}\n\nResume text:\n{resume_text}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=CandidateCard,
        ),
    )
    data = json.loads(response.text)
    return CandidateCard(**data)


def save_candidate_card(card: CandidateCard, output_path: str = "data/candidate_cards.json") -> None:
    """Appends a candidate card to the JSON file (creates it if missing)."""
    file_path = Path(output_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    existing: list[dict] = []
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                existing = json.load(f)
            except json.JSONDecodeError:
                existing = []

    existing.append(card.model_dump())

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)

    print(f"Saved card for '{card.name}' to {output_path}")


def process_resume(resume_path: str, output_path: str = "data/candidate_cards.json") -> CandidateCard:
    """Full flow: resume file (pdf/docx/html) -> text -> Gemini extraction -> save -> return card."""
    resume_text = extract_resume_text(resume_path)
    card = extract_candidate_card(resume_text)
    save_candidate_card(card, output_path)
    return card


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        resume_path = sys.argv[1]
        card = process_resume(resume_path, output_path="data/candidate_cards.json")
    else:
        print("No resume path given — using built-in dummy resume text.")
        print("(Run `python -m analysis.candidate_extractor <path>` to test a real file.)\n")

        DUMMY_RESUME_TEXT = """
        Anand Kumar
        B.Sc. IT student, Ranchi University. Self-taught full-stack JavaScript developer.

        Skills: React, Node.js, Express, NestJS, TypeScript, PostgreSQL, MongoDB,
        Redux, Socket.io, Tailwind CSS, GSAP

        Projects:
        - RepoLens AI: GitHub repo analyzer using Gemini and Mistral for code insights
        - Recall AI: AI-powered content recall and retrieval tool
        - Affectra: Emotion-based recommendation platform using MediaPipe and Redux

        Currently a trial-period Backend Developer Intern at Pearl Thought, working
        with NestJS. Built a Task Manager Dashboard with GSAP animations. Active
        on GitHub, maintains a portfolio site.
        """
        card = extract_candidate_card(DUMMY_RESUME_TEXT)
        save_candidate_card(card, output_path="data/candidate_cards.json")

    print(json.dumps(card.model_dump(), indent=2, ensure_ascii=False))
