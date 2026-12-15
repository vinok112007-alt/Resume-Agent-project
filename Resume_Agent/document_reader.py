from pathlib import Path
import fitz
from docx import Document

def read_resume_file(file_path: str) -> str:
    """Read text from a PDF or DOCX resume."""
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        text_parts = []
        with fitz.open(file_path) as pdf:
            for page in pdf:
                text_parts.append(page.get_text())
        text = "\n".join(text_parts)

    elif suffix == ".docx":
        doc = Document(file_path)
        text = "\n".join(p.text for p in doc.paragraphs)
        for table in doc.tables:
            for row in table.rows:
                text += "\n" + " | ".join(cell.text for cell in row.cells)
    else:
        raise ValueError("Only PDF and DOCX resume files are supported.")

    if not text.strip():
        raise ValueError("No readable text found. The resume may be a scanned image.")
    return text
