from pathlib import Path

import pytest

from resume_screener.errors import JobDescriptionError
from resume_screener.jd_parser import detect_years_experience, load_job_description


def test_load_job_description(tmp_path: Path) -> None:
    path = tmp_path / "job.txt"
    path.write_text(
        "Python backend developer role with REST APIs, SQL, testing, and 3+ years of experience.",
        encoding="utf-8",
    )

    assert "Python backend" in load_job_description(path)


def test_short_job_description_rejected(tmp_path: Path) -> None:
    path = tmp_path / "job.txt"
    path.write_text("Too short", encoding="utf-8")

    with pytest.raises(JobDescriptionError):
        load_job_description(path)


def test_detect_years_experience() -> None:
    assert detect_years_experience("Requires 5+ years with Python.") == 5
