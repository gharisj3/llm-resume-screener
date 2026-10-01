"""Anthropic Claude structured extraction client."""

from __future__ import annotations

import json
from typing import TypeVar

from anthropic import Anthropic
from pydantic import BaseModel, ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import Settings, get_settings
from .errors import ClaudeExtractionError, ValidationFailure
from .schemas import JobDescriptionProfile, ResumeProfile
from .utils import extract_json_object

T = TypeVar("T", bound=BaseModel)
MAX_CORRECTION_ATTEMPTS = 2


JD_SCHEMA_HINT = {
    "role_title": "string",
    "required_skills": ["string"],
    "preferred_skills": ["string"],
    "responsibilities": ["string"],
    "min_years_experience": 0,
    "education_requirements": ["string"],
    "certifications": ["string"],
    "domain_keywords": ["string"],
}

RESUME_SCHEMA_HINT = {
    "candidate_name": "string",
    "headline": "string",
    "skills": ["string"],
    "years_experience": 0,
    "work_history_summary": ["string"],
    "education": ["string"],
    "certifications": ["string"],
    "projects": ["string"],
    "domain_experience": ["string"],
}


class ClaudeExtractor:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        if not self.settings.anthropic_api_key:
            raise ClaudeExtractionError("ANTHROPIC_API_KEY is required unless --dry-run is used.")
        self.client = Anthropic(api_key=self.settings.anthropic_api_key)

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3))
    def _message(self, prompt: str) -> str:
        response = self.client.messages.create(
            model=self.settings.anthropic_model,
            max_tokens=1800,
            temperature=0,
            system=(
                "Extract job-relevant technical screening data only. "
                "Return valid JSON only. Do not infer protected attributes or hiring decisions."
            ),
            messages=[{"role": "user", "content": prompt}],
        )
        text_parts = [
            block.text for block in response.content if getattr(block, "type", "") == "text"
        ]
        return "\n".join(text_parts).strip()

    def _extract(self, text: str, schema_hint: dict, model_type: type[T], label: str) -> T:
        prompt = (
            f"Extract a {label} JSON object matching this shape:\n"
            f"{json.dumps(schema_hint, indent=2)}\n\n"
            "Use only job-relevant technical evidence. If a field is unknown, use an empty list, empty string, 0, "
            "or 'Unknown candidate' as appropriate.\n\n"
            f"Input text:\n{text}"
        )

        last_error = ""
        raw = ""
        for attempt in range(MAX_CORRECTION_ATTEMPTS + 1):
            raw = self._message(
                prompt if attempt == 0 else self._correction_prompt(raw, last_error, schema_hint)
            )
            try:
                data = extract_json_object(raw)
                return model_type.model_validate(data)
            except (TypeError, ValueError, json.JSONDecodeError, ValidationError) as exc:
                last_error = str(exc)
        raise ValidationFailure(f"Claude returned invalid {label} JSON after correction attempts.")

    @staticmethod
    def _correction_prompt(raw: str, error: str, schema_hint: dict) -> str:
        return (
            "The previous response was invalid. Return corrected JSON only.\n"
            f"Validation error:\n{error}\n\n"
            f"Required shape:\n{json.dumps(schema_hint, indent=2)}\n\n"
            f"Previous response:\n{raw}"
        )

    def extract_job_description(self, text: str) -> JobDescriptionProfile:
        return self._extract(text, JD_SCHEMA_HINT, JobDescriptionProfile, "job description profile")

    def extract_resume(self, text: str) -> ResumeProfile:
        return self._extract(text, RESUME_SCHEMA_HINT, ResumeProfile, "resume profile")


def sample_job_profile() -> JobDescriptionProfile:
    return JobDescriptionProfile(
        role_title="Python Backend Developer",
        required_skills=["Python", "REST APIs", "SQL", "Testing"],
        preferred_skills=["Docker", "AWS", "FastAPI"],
        responsibilities=[
            "Build and maintain backend services.",
            "Write automated tests.",
            "Collaborate with product and data teams.",
        ],
        min_years_experience=3,
        education_requirements=["Computer Science or equivalent experience"],
        certifications=["AWS Certified Developer"],
        domain_keywords=["SaaS", "API integrations"],
    )


def sample_resume_profile() -> ResumeProfile:
    return ResumeProfile(
        candidate_name="Jordan Lee",
        headline="Backend developer focused on Python services",
        skills=["Python", "REST APIs", "SQL", "pytest", "Docker", "FastAPI"],
        years_experience=4,
        work_history_summary=[
            "Built internal APIs and reporting services for a B2B software platform.",
            "Improved test coverage and release reliability.",
        ],
        education=["B.S. Computer Science"],
        certifications=[],
        projects=["FastAPI inventory service with PostgreSQL and Docker"],
        domain_experience=["SaaS", "API integrations"],
    )
