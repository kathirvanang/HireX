from io import BytesIO

from pypdf import PdfReader
from docx import Document


MAX_RESUME_SIZE = 5 * 1024 * 1024  # 5 MB


def validate_resume_file(file):
    if not file:
        raise ValueError("Please upload a resume file.")

    if file.size == 0:
        raise ValueError("Uploaded file is empty.")

    if file.size > MAX_RESUME_SIZE:
        raise ValueError("Resume file must be smaller than 5 MB.")

    file_name = file.name.lower()

    if not (file_name.endswith(".pdf") or file_name.endswith(".docx")):
        raise ValueError("Only PDF and DOCX files are supported.")

    file.seek(0)
    signature = file.read(8)
    file.seek(0)

    if file_name.endswith(".pdf") and not signature.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file.")

    if file_name.endswith(".docx") and not signature.startswith(b"PK"):
        raise ValueError("Invalid DOCX file.")


def extract_text_from_pdf(file):
    try:
        file.seek(0)
        reader = PdfReader(file)

        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text_parts.append(page_text)

        return "\n".join(text_parts)

    except ValueError:
        raise
    except Exception:
        raise ValueError("Unable to read this PDF file.")


def extract_text_from_docx(file):
    try:
        file.seek(0)
        document = Document(file)

        return "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

    except Exception:
        raise ValueError("Unable to read this DOCX file.")


def extract_resume_text(file):
    validate_resume_file(file)

    file_name = file.name.lower()

    if file_name.endswith(".pdf"):
        text = extract_text_from_pdf(file)
    else:
        text = extract_text_from_docx(file)

    if not text.strip():
        raise ValueError(
            "No readable text found. Please upload a text-based resume."
        )

    return text.strip()