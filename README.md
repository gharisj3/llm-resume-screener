# Resume Screener

Evidence-linked technical screening reports against a job description, using one explicit rubric for every candidate.

[![CI](https://github.com/gharisj3/llm-resume-screener/actions/workflows/ci.yml/badge.svg)](https://github.com/gharisj3/llm-resume-screener/actions/workflows/ci.yml)

## Why this exists

Hiring teams need a consistent way to compare job-relevant evidence across application batches. This CLI extracts structured facts, applies a deterministic rubric, and returns review notes that a person can inspect. It does not make hiring decisions.

This is a public reimplementation of patterns I've used in production client work. Client code and data are not included.

## Architecture

```mermaid
flowchart LR
    JD[Job description] --> E[Structured profile]
    CV[CV text or PDF] --> E
    E --> V[Pydantic validation]
    V --> R[Deterministic rubric]
    R --> O[Ranked JSON or Markdown]
    F[Recorded synthetic profiles] --> R
    K[Optional Anthropic API] -. extraction .-> E
```

- `resume_screener/`: extraction, schemas, rubric, report generation, and CLI.
- `fixtures/batch_screen.json`: three synthetic CV profiles and one job profile for an offline batch.
- `scripts/demo_batch.py`: ranks fixture profiles without API calls.

## Guardrails and security model

The model can extract job-related skills, experience, and evidence from supplied text. It cannot assign a final hiring outcome: deterministic Python calculates rubric scores and a human reviews the report. The rubric does not use protected attributes. API keys are read from the environment, and tests do not call external services. Reports should be treated as sensitive applicant data when real CVs are used.

## Quickstart

```sh
python -m venv .venv
# Linux/macOS: . .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
make setup
make test
make demo
```

For live extraction, set `ANTHROPIC_API_KEY` and run:

```sh
resume-screener screen --job examples/job_description.txt --resume path/to/resume.pdf --output report.json --markdown report.md
```

## Demo

`make demo` uses the recorded synthetic fixture and makes no network request.

```text
Fixture mode: using synthetic CV profiles; no model or network call.
{
  "job": "Python Backend Engineer",
  "ranked_candidates": [
    {"candidate": "Jordan Lee", "score": 90.83, "matched_evidence": ["Python", "REST APIs", "SQL", "pytest"]},
    {"candidate": "Casey Morgan", "score": 60.0, "matched_evidence": ["Python", "REST APIs", "SQL"]},
    {"candidate": "Riley Chen", "score": 11.67, "matched_evidence": []}
  ]
}
```

Scores and ordering come from the checked-in rubric and fixture data; they are not hiring recommendations.

## Evaluation and testing

Run `make test` for the pytest suite. Unit tests cover schema validation, parsing, scoring, reporting, PDF extraction, and CLI behavior. The fixture batch uses the same deterministic scorer for all candidates. The local suite passes 14 tests. `ruff check .` and `ruff format --check .` pass after formatting.

## Design decisions and trade-offs

- A deterministic rubric makes batch scoring repeatable and inspectable.
- Pydantic rejects malformed extraction before scoring.
- Anthropic is an optional extraction adapter; fixture mode needs no provider account.
- PDF support is kept at the CLI boundary so the scoring engine accepts structured profiles.

## Production notes

A deployed service would need authenticated access, encryption and retention rules for applicant data, rate limits, request-level audit records, cost controls, and monitoring. Hiring use requires human review and jurisdiction-specific policy review.

## Author

Muhammad Gharis Javed — AI Engineer / AI Architect · github.com/gharisj3 · linkedin.com/in/muhammadgharis-javed


