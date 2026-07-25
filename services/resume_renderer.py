"""
Render a ResumeRenderModel into ATS-friendly
DOCX, PDF and HTML formats.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Pt
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from schemas.resume_render_model import ResumeRenderModel


class ResumeRenderer:

    # ==========================================================
    # Public API
    # ==========================================================

    def render_docx(
        self,
        resume: ResumeRenderModel,
        output_path: str | Path,
    ) -> Path:

        output_path = Path(output_path)

        document = Document()

        self._title(document, resume)
        self._summary(document, resume)
        self._skills(document, resume)
        self._experience(document, resume)
        self._projects(document, resume)
        self._education(document, resume)
        self._certifications(document, resume)

        document.save(output_path)

        return output_path

    def render_pdf(
        self,
        resume: ResumeRenderModel,
        output_path: str | Path,
    ) -> Path:

        output_path = Path(output_path)

        styles = getSampleStyleSheet()

        story = []

        story.append(
            Paragraph(
                f"<b>{resume.candidate_name}</b>",
                styles["Heading1"],
            )
        )

        contact = self._contact_string(resume)

        if contact:
            story.append(
                Paragraph(
                    contact,
                    styles["BodyText"],
                )
            )

        story.append(Spacer(1, 12))

        if resume.summary:

            story.append(
                Paragraph(
                    "<b>Professional Summary</b>",
                    styles["Heading2"],
                )
            )

            story.append(
                Paragraph(
                    resume.summary,
                    styles["BodyText"],
                )
            )

        if resume.skills:

            story.append(Spacer(1, 10))

            story.append(
                Paragraph(
                    "<b>Skills</b>",
                    styles["Heading2"],
                )
            )

            story.append(
                Paragraph(
                    ", ".join(resume.skills),
                    styles["BodyText"],
                )
            )

        if resume.experience:

            story.append(Spacer(1, 10))

            story.append(
                Paragraph(
                    "<b>Experience</b>",
                    styles["Heading2"],
                )
            )

            for exp in resume.experience:

                story.append(
                    Paragraph(
                        f"<b>{exp.title}</b> - {exp.company or ''}",
                        styles["BodyText"],
                    )
                )

                for bullet in exp.bullets:

                    story.append(
                        Paragraph(
                            f"• {bullet}",
                            styles["BodyText"],
                        )
                    )

        if resume.projects:

            story.append(Spacer(1, 10))

            story.append(
                Paragraph(
                    "<b>Projects</b>",
                    styles["Heading2"],
                )
            )

            for project in resume.projects:

                story.append(
                    Paragraph(
                        f"<b>{project.title}</b>",
                        styles["BodyText"],
                    )
                )

                story.append(
                    Paragraph(
                        project.description,
                        styles["BodyText"],
                    )
                )

                if project.technologies:

                    story.append(
                        Paragraph(
                            "Technologies: "
                            + ", ".join(project.technologies),
                            styles["BodyText"],
                        )
                    )

        if resume.education:

            story.append(Spacer(1, 10))

            story.append(
                Paragraph(
                    "<b>Education</b>",
                    styles["Heading2"],
                )
            )

            for edu in resume.education:

                story.append(
                    Paragraph(
                        f"{edu.degree} • {edu.institution}",
                        styles["BodyText"],
                    )
                )

        if resume.certifications:

            story.append(Spacer(1, 10))

            story.append(
                Paragraph(
                    "<b>Certifications</b>",
                    styles["Heading2"],
                )
            )

            for cert in resume.certifications:

                story.append(
                    Paragraph(
                        f"• {cert}",
                        styles["BodyText"],
                    )
                )

        pdf = SimpleDocTemplate(str(output_path))

        pdf.build(story)

        return output_path

    def render_html(
        self,
        resume: ResumeRenderModel,
        output_path: str | Path,
    ) -> Path:

        output_path = Path(output_path)

        html = f"""
<!DOCTYPE html>
<html>

<head>
<meta charset="utf-8">
<title>{resume.candidate_name}</title>
</head>

<body>

<h1>{resume.candidate_name}</h1>

<p>{self._contact_string(resume)}</p>

<h2>Professional Summary</h2>

<p>{resume.summary or ""}</p>

<h2>Skills</h2>

<ul>
{''.join(f"<li>{skill}</li>" for skill in resume.skills)}
</ul>

<h2>Experience</h2>

{
''.join(
f'''
<h3>{exp.title} - {exp.company or ""}</h3>
<ul>
{''.join(f"<li>{b}</li>" for b in exp.bullets)}
</ul>
'''
for exp in resume.experience
)
}

<h2>Projects</h2>

{
''.join(
f'''
<h3>{project.title}</h3>
<p>{project.description}</p>
<p><strong>Technologies:</strong> {", ".join(project.technologies)}</p>
'''
for project in resume.projects
)
}

<h2>Education</h2>

<ul>
{
''.join(
f"<li>{edu.degree} • {edu.institution}</li>"
for edu in resume.education
)
}
</ul>

<h2>Certifications</h2>

<ul>
{
''.join(
f"<li>{cert}</li>"
for cert in resume.certifications
)
}
</ul>

</body>
</html>
"""

        output_path.write_text(
            html,
            encoding="utf-8",
        )

        return output_path

    # ==========================================================
    # DOCX Helpers
    # ==========================================================

    def _heading(
        self,
        document: Document,
        text: str,
    ) -> None:

        document.add_heading(
            text,
            level=2,
        )

    def _contact_string(
        self,
        resume: ResumeRenderModel,
    ) -> str:

        return " | ".join(
            str(value)
            for value in resume.contact_info.values()
            if value
        )

    def _title(
        self,
        document: Document,
        resume: ResumeRenderModel,
    ) -> None:

        heading = document.add_heading(
            resume.candidate_name,
            level=1,
        )

        heading.runs[0].font.size = Pt(20)

        contact = self._contact_string(resume)

        if contact:
            document.add_paragraph(contact)

    def _summary(
        self,
        document: Document,
        resume: ResumeRenderModel,
    ) -> None:

        if not resume.summary:
            return

        self._heading(
            document,
            "Professional Summary",
        )

        document.add_paragraph(
            resume.summary,
        )

    def _skills(
        self,
        document: Document,
        resume: ResumeRenderModel,
    ) -> None:

        if not resume.skills:
            return

        self._heading(
            document,
            "Skills",
        )

        document.add_paragraph(
            ", ".join(resume.skills),
        )

    def _experience(
        self,
        document: Document,
        resume: ResumeRenderModel,
    ) -> None:

        if not resume.experience:
            return

        self._heading(
            document,
            "Experience",
        )

        for exp in resume.experience:

            document.add_heading(
                f"{exp.title} - {exp.company or ''}",
                level=3,
            )

            for bullet in exp.bullets:

                document.add_paragraph(
                    bullet,
                    style="List Bullet",
                )

    def _projects(
        self,
        document: Document,
        resume: ResumeRenderModel,
    ) -> None:

        if not resume.projects:
            return

        self._heading(
            document,
            "Projects",
        )

        for project in resume.projects:

            document.add_heading(
                project.title,
                level=3,
            )

            document.add_paragraph(
                project.description,
            )

            if project.technologies:

                document.add_paragraph(
                    "Technologies: "
                    + ", ".join(project.technologies)
                )

    def _education(
        self,
        document: Document,
        resume: ResumeRenderModel,
    ) -> None:

        if not resume.education:
            return

        self._heading(
            document,
            "Education",
        )

        for edu in resume.education:

            document.add_paragraph(
                f"{edu.degree} • {edu.institution}",
            )

    def _certifications(
        self,
        document: Document,
        resume: ResumeRenderModel,
    ) -> None:

        if not resume.certifications:
            return

        self._heading(
            document,
            "Certifications",
        )

        for cert in resume.certifications:

            document.add_paragraph(
                cert,
                style="List Bullet",
            )