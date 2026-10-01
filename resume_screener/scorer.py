"""Transparent technical-fit scoring."""

from __future__ import annotations

from .errors import ScoringError
from .schemas import CandidateScore, JobDescriptionProfile, ResumeProfile
from .utils import normalize_token

WEIGHTS = {
    "required": 0.40,
    "preferred": 0.15,
    "experience": 0.20,
    "domain": 0.10,
    "education": 0.05,
    "certification": 0.05,
    "project": 0.05,
}


def _contains_skill(needle: str, haystack: list[str]) -> bool:
    n = normalize_token(needle)
    return any(
        n and (n == normalize_token(item) or n in normalize_token(item)) for item in haystack
    )


def _match_items(required: list[str], available: list[str]) -> tuple[list[str], list[str]]:
    matched = [item for item in required if _contains_skill(item, available)]
    missing = [item for item in required if item not in matched]
    return matched, missing


def _ratio_score(matched: int, total: int) -> float:
    if total == 0:
        return 100.0
    return round((matched / total) * 100, 2)


def _tier(score: float) -> str:
    if score >= 85:
        return "excellent"
    if score >= 70:
        return "strong"
    if score >= 50:
        return "moderate"
    return "weak"


def _recommendation(score: float, missing_required: list[str]) -> str:
    if score >= 70 and not missing_required:
        return "advance_to_human_review"
    if score >= 50:
        return "review_gaps_before_interview"
    return "not_enough_job_relevant_match"


def score_candidate(job: JobDescriptionProfile, resume: ResumeProfile) -> CandidateScore:
    try:
        matched_required, missing_required = _match_items(job.required_skills, resume.skills)
        matched_preferred, _ = _match_items(job.preferred_skills, resume.skills)
        matched_domain, missing_domain = _match_items(
            job.domain_keywords, resume.domain_experience + resume.projects
        )
        matched_education, missing_education = _match_items(
            job.education_requirements, resume.education
        )
        matched_certs, missing_certs = _match_items(job.certifications, resume.certifications)

        required_score = _ratio_score(len(matched_required), len(job.required_skills))
        preferred_score = _ratio_score(len(matched_preferred), len(job.preferred_skills))
        domain_score = _ratio_score(len(matched_domain), len(job.domain_keywords))
        education_score = _ratio_score(len(matched_education), len(job.education_requirements))
        certification_score = _ratio_score(len(matched_certs), len(job.certifications))

        if job.min_years_experience <= 0:
            experience_score = 100.0
        else:
            experience_score = round(
                min(resume.years_experience / job.min_years_experience, 1.0) * 100, 2
            )

        project_pool = " ".join(resume.projects)
        project_matches = sum(
            1
            for skill in job.required_skills + job.preferred_skills
            if _contains_skill(skill, [project_pool])
        )
        project_total = len(job.required_skills + job.preferred_skills)
        project_score = _ratio_score(project_matches, project_total)

        overall = round(
            required_score * WEIGHTS["required"]
            + preferred_score * WEIGHTS["preferred"]
            + experience_score * WEIGHTS["experience"]
            + domain_score * WEIGHTS["domain"]
            + education_score * WEIGHTS["education"]
            + certification_score * WEIGHTS["certification"]
            + project_score * WEIGHTS["project"],
            2,
        )

        strengths = []
        if matched_required:
            strengths.append(f"Matches required skills: {', '.join(matched_required)}.")
        if resume.years_experience >= job.min_years_experience:
            strengths.append("Meets or exceeds the stated experience requirement.")
        if matched_domain:
            strengths.append(f"Shows relevant domain exposure: {', '.join(matched_domain)}.")

        gaps = []
        if missing_required:
            gaps.append(f"Missing required skills: {', '.join(missing_required)}.")
        if resume.years_experience < job.min_years_experience:
            gaps.append(
                f"Experience is below the stated minimum of {job.min_years_experience} years."
            )
        if missing_domain:
            gaps.append(f"Domain keywords not clearly evidenced: {', '.join(missing_domain)}.")
        if missing_education:
            gaps.append(
                f"Education requirements not clearly evidenced: {', '.join(missing_education)}."
            )
        if missing_certs:
            gaps.append(f"Certifications not clearly evidenced: {', '.join(missing_certs)}.")

        risk_flags = []
        if missing_required:
            risk_flags.append("One or more job-relevant must-have skills are not evidenced.")
        if not resume.skills:
            risk_flags.append("No skills were extracted from the resume text.")

        recommendation = _recommendation(overall, missing_required)
        summary = (
            f"Technical fit estimate for {resume.candidate_name} against {job.role_title}: "
            f"{overall}/100. Human review is required before any hiring action."
        )

        return CandidateScore(
            overall_score=overall,
            score_tier=_tier(overall),  # type: ignore[arg-type]
            must_have_score=required_score,
            preferred_skill_score=preferred_score,
            experience_score=experience_score,
            domain_score=domain_score,
            education_score=education_score,
            certification_score=certification_score,
            project_score=project_score,
            matched_required_skills=matched_required,
            missing_required_skills=missing_required,
            matched_preferred_skills=matched_preferred,
            strengths=strengths,
            gaps=gaps,
            risk_flags=risk_flags,
            recommendation=recommendation,  # type: ignore[arg-type]
            summary=summary,
        )
    except Exception as exc:
        if isinstance(exc, ScoringError):
            raise
        raise ScoringError("Candidate scoring failed.") from exc
