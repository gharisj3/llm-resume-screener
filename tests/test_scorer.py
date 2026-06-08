from resume_screener.schemas import JobDescriptionProfile, ResumeProfile
from resume_screener.scorer import score_candidate


def test_score_candidate_flags_missing_required_skill() -> None:
    job = JobDescriptionProfile(
        role_title="Python Backend Developer",
        required_skills=["Python", "SQL", "Testing"],
        preferred_skills=["Docker"],
        min_years_experience=3,
    )
    resume = ResumeProfile(
        candidate_name="Fictional Candidate",
        skills=["Python", "Docker"],
        years_experience=2,
    )

    score = score_candidate(job, resume)

    assert score.overall_score < 70
    assert "SQL" in score.missing_required_skills
    assert score.risk_flags
    assert score.recommendation in {"review_gaps_before_interview", "not_enough_job_relevant_match"}


def test_score_candidate_strong_match() -> None:
    job = JobDescriptionProfile(
        role_title="Python Backend Developer",
        required_skills=["Python", "SQL"],
        preferred_skills=["Docker"],
        min_years_experience=3,
        domain_keywords=["SaaS"],
    )
    resume = ResumeProfile(
        candidate_name="Fictional Candidate",
        skills=["Python", "SQL", "Docker"],
        years_experience=5,
        domain_experience=["SaaS"],
    )

    score = score_candidate(job, resume)

    assert score.overall_score >= 85
    assert score.recommendation == "advance_to_human_review"
