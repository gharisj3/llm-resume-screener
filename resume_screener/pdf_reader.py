"""PDF resume text extraction."""

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from .errors import ResumeReadError
from .utils import clean_text


def extract_text_from_pdf(path: str | Path) -> str:
    pdf_path = Path(path)
    if not pdf_path.exists():
        raise ResumeReadError(f"Resume PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise ResumeReadError("Resume input must be a PDF file.")

    try:
        reader = PdfReader(str(pdf_path))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise ResumeReadError("Resume PDF is encrypted and cannot be read.") from exc
        pages = [page.extract_text() or "" for page in reader.pages]
    except PdfReadError as exc:
        raise ResumeReadError("Resume PDF is invalid or unreadable.") from exc
    except OSError as exc:
        raise ResumeReadError("Resume PDF could not be opened.") from exc

    text = clean_text("\n".join(pages))
    if not text:
        raise ResumeReadError(
            "No readable text was extracted. Scanned PDFs require OCR, which is not included."
        )
    return text
