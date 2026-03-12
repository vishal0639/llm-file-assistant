"""One-off script to create sample DOCX resumes in the resumes folder."""
import sys
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from docx import Document
from docx.shared import Pt

RESUMES_DIR = Path(__file__).resolve().parent.parent / "resumes"
RESUMES_DIR.mkdir(parents=True, exist_ok=True)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14 if level == 1 else 12)
    p.space_after = Pt(6)


def add_para(doc, text):
    doc.add_paragraph(text)


def make_docx(name, title, lines):
    doc = Document()
    add_heading(doc, name)
    add_heading(doc, title, level=2)
    for line in lines:
        add_para(doc, line)
    return doc


# Resume 1: Python-focused
doc1 = make_docx(
    "Chris Lee",
    "Python Developer | chris.lee@email.com",
    [
        "Summary: Python developer with 3+ years building APIs and data tools.",
        "Experience: Backend Developer at API Co (2020–Present). Python, FastAPI, PostgreSQL.",
        "Skills: Python, FastAPI, SQL, Docker, Git.",
        "Education: B.S. CS, Tech University (2020).",
    ],
)
doc1.save(RESUMES_DIR / "resume_chris_lee.docx")

# Resume 2: Data/Python
doc2 = make_docx(
    "Jordan Taylor",
    "Data Engineer | jordan.taylor@email.com",
    [
        "Summary: Data engineer with strong Python and SQL skills.",
        "Experience: Data Engineer at DataCo (2019–Present). ETL with Python and Spark.",
        "Skills: Python, PySpark, SQL, AWS, Airflow.",
        "Education: M.S. Data Science (2019).",
    ],
)
doc2.save(RESUMES_DIR / "resume_jordan_taylor.docx")

print("Created resume_chris_lee.docx and resume_jordan_taylor.docx in resumes/")
