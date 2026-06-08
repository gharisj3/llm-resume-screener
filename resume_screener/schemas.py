"""Pydantic models for structured screening data."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class StrictBaseModel(BaseModel):
    model_config = {"extra": "forbid"}


class JobDescriptionProfile(StrictBaseModel):
    role_title: str = "Unspecified role"
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    min_years_experience: int = Field(default=0, ge=0, le=60)
    education_requirements: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    domain_keywords: list[str] = Field(default_factory=list)

    @field_validator("role_title")
    @classmethod
    def role_title_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("role_title cannot be blank")
        return value


class ResumeProfile(StrictBaseModel):
    candidate_name: str = "Unknown candidate"
    headline: str = ""
    skills: list[str] = Field(default_factory=list)
    years_experience: int = Field(default=0, ge=0, le=60)
    work_history_summary: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    domain_experience: list[str] = Field(default_factory=list)


class CandidateScore(StrictBaseModel):
    overall_score: float = Field(ge=0, le=100)
    score_tier: Literal["excellent", "strong", "moderate", "weak"]
    must_have_score: float = Field(ge=0, le=100)
    preferred_skill_score: float = Field(ge=0, le=100)
    experience_score: float = Field(ge=0, le=100)
    domain_score: float = Field(ge=0, le=100)
    education_score: float = Field(ge=0, le=100)
    certification_score: float = Field(ge=0, le=100)
    project_score: float = Field(default=0, ge=0, le=100)
    matched_required_skills: list[str] = Field(default_factory=list)
    missing_required_skills: list[str] = Field(default_factory=list)
    matched_preferred_skills: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    risk_flags: list[str] = Field(default_factory=list)
    recommendation: Literal[
        "advance_to_human_review",
        "review_gaps_before_interview",
        "not_enough_job_relevant_match",
    ]
    summary: str


class ScreeningReport(StrictBaseModel):
    job_profile: JobDescriptionProfile
    resume_profile: ResumeProfile
    candidate_score: CandidateScore
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    scoring_version: str = "v1"
