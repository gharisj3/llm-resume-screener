from pathlib import Path

import pytest

from resume_screener.errors import ResumeReadError
from resume_screener.pdf_reader import extract_text_from_pdf


def test_missing_pdf_raises() -> None:
    with pytest.raises(ResumeReadError):
        extract_text_from_pdf("missing.pdf")


def test_non_pdf_raises(tmp_path: Path) -> None:
    path = tmp_path / "resume.txt"
    path.write_text("Not a PDF", encoding="utf-8")

    with pytest.raises(ResumeReadError):
        extract_text_from_pdf(path)
