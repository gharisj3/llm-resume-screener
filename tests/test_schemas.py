import pytest
from pydantic import ValidationError

from resume_screener.schemas import CandidateScore, JobDescriptionProfile


def test_job_profile_defaults_lists() -> None:
    profile = JobDescriptionProfile(role_title="Backend Developer")

    assert profile.required_skills == []
    assert profile.min_years_experience == 0


def test_invalid_score_range_rejected() -> None:
    with pytest.raises(ValidationError):
        CandidateScore(
            overall_score=101,
            score_tier="strong",
            must_have_score=100,
            preferred_skill_score=100,
            experience_score=100,
            domain_score=100,
            education_score=100,
            certification_score=100,
            recommendation="advance_to_human_review",
            summary="Invalid score.",
        )
