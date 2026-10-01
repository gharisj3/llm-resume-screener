"""Rank synthetic CV profiles using the same deterministic rubric as the CLI."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from resume_screener.schemas import JobDescriptionProfile, ResumeProfile
from resume_screener.scorer import score_candidate

FIXTURE = ROOT / "fixtures" / "batch_screen.json"


def main() -> None:
    data = json.loads(FIXTURE.read_text(encoding="utf-8-sig"))
    job = JobDescriptionProfile.model_validate(data["job"])
    results = []
    for raw_resume in data["candidates"]:
        resume = ResumeProfile.model_validate(raw_resume)
        score = score_candidate(job, resume)
        # The explanation names rubric matches and gaps based on fixture CV fields.
        results.append(
            {
                "candidate": resume.candidate_name,
                "score": score.overall_score,
                "matched_evidence": score.matched_required_skills,
                "gaps": score.missing_required_skills,
                "recommendation": score.recommendation,
            }
        )
    results.sort(key=lambda item: (-item["score"], item["candidate"]))
    print("Fixture mode: using synthetic CV profiles; no model or network call.")
    print(json.dumps({"job": job.role_title, "ranked_candidates": results}, indent=2))


if __name__ == "__main__":
    main()
