from resume_screener.report import report_to_json, report_to_markdown
from resume_screener.schemas import ScreeningReport
from resume_screener.scorer import score_candidate
from resume_screener.claude_client import sample_job_profile, sample_resume_profile


def test_report_generation_contains_human_review_note() -> None:
    report = ScreeningReport(
        job_profile=sample_job_profile(),
        resume_profile=sample_resume_profile(),
        candidate_score=score_candidate(sample_job_profile(), sample_resume_profile()),
    )

    assert "overall_score" in report_to_json(report)
    assert "Human review is required" in report_to_markdown(report)
