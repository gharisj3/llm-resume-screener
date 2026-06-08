"""JSON and Markdown report generation."""

from __future__ import annotations

import json
from pathlib import Path

from .schemas import ScreeningReport
from .utils import write_text_file


def report_to_json(report: ScreeningReport) -> str:
    return json.dumps(report.model_dump(mode="json"), indent=2)


def report_to_markdown(report: ScreeningReport) -> str:
    score = report.candidate_score
    resume = report.resume_profile
    job = report.job_profile

    def bullets(items: list[str]) -> str:
        return "\n".join(f"- {item}" for item in items) if items else "- None clearly evidenced"

    return f"""# Resume Screening Report

## Candidate Summary

Candidate: {resume.candidate_name}
Role: {job.role_title}
Summary: {score.summary}

## Overall Score

{score.overall_score}/100 ({score.score_tier})

Recommendation: {score.recommendation}

## Score Breakdown

| Category | Score |
| --- | ---: |
| Required skills | {score.must_have_score} |
| Preferred skills | {score.preferred_skill_score} |
| Experience | {score.experience_score} |
| Domain relevance | {score.domain_score} |
| Education | {score.education_score} |
| Certifications | {score.certification_score} |
| Projects | {score.project_score} |

## Matched Skills

Required:
{bullets(score.matched_required_skills)}

Preferred:
{bullets(score.matched_preferred_skills)}

## Missing Skills

{bullets(score.missing_required_skills)}

## Strengths

{bullets(score.strengths)}

## Gaps

{bullets(score.gaps)}

## Human Review Notes

- This score is a technical fit estimate, not a hiring decision.
- Review the original resume and job description before taking action.
- Validate that all scoring criteria are job-related and fair.

## Ethical Use Reminder

Do not use this report as the sole basis for hiring decisions. Do not score, infer, or act on protected attributes such as age, gender, religion, ethnicity, nationality, marital status, disability, political views, or health status.
"""


def save_json_report(report: ScreeningReport, path: str | Path) -> None:
    write_text_file(path, report_to_json(report))


def save_markdown_report(report: ScreeningReport, path: str | Path) -> None:
    write_text_file(path, report_to_markdown(report))
