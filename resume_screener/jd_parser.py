"""Job description loading and lightweight normalization helpers."""

from __future__ import annotations

import re
from pathlib import Path

from .errors import JobDescriptionError
from .utils import clean_text


MIN_JD_LENGTH = 80


def load_job_description(path: str | Path) -> str:
    jd_path = Path(path)
    if not jd_path.exists():
        raise JobDescriptionError(f"Job description file not found: {jd_path}")
    if not jd_path.is_file():
        raise JobDescriptionError("Job description path must be a text file.")
    try:
        text = clean_text(jd_path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as exc:
        raise JobDescriptionError("Job description must be UTF-8 text.") from exc
    validate_job_description_text(text)
    return text


def validate_job_description_text(text: str) -> None:
    if len(clean_text(text)) < MIN_JD_LENGTH:
        raise JobDescriptionError("Job description is too short to score reliably.")


def split_bullets(text: str) -> list[str]:
    items: list[str] = []
    for line in text.splitlines():
        item = re.sub(r"^\s*[-*•\d.)]+\s*", "", line).strip()
        if item:
            items.append(item)
    return items


def detect_years_experience(text: str) -> int:
    matches = re.findall(r"(\d+)\+?\s*(?:years|yrs)", text, flags=re.IGNORECASE)
    return min((int(match) for match in matches), default=0)
