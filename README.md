# llm-resume-screener

`llm-resume-screener` is a lightweight Python command-line tool for producing structured, human-reviewable resume screening reports. It accepts a job description text file and a PDF resume, optionally uses Claude for structured extraction, validates the result with Pydantic, and generates JSON or Markdown output.

The project is designed as a human-assistive technical fit estimator. It must not be used as the sole basis for hiring decisions.

## Who This Is For

- Recruiters and hiring teams who need a transparent first-pass technical fit summary.
- Engineering managers who want consistent job-relevant review notes.
- Developers studying small CLI-based AI workflow architecture.

## Features

- Pure Python CLI with no frontend and no database.
- PDF text extraction with `pypdf`.
- Job description loading and validation.
- Optional Anthropic Claude structured extraction.
- Pydantic models for job, resume, score, and report data.
- Explainable scoring model with weighted categories.
- JSON and Markdown report generation.
- Dry-run mode that does not require an API key.
- Tests that do not call external AI services.

## Architecture Overview

```text
Job Description File
  -> JD Parser
  -> Claude Structured Extraction
PDF Resume
  -> Resume Text Extractor
  -> Claude Structured Extraction
Structured Data
  -> Pydantic Validation
  -> Scoring Engine
  -> JSON / Markdown Report
```

## Repository Structure

```text
resume_screener/      Core Python package
examples/             Sample job, fictional resume text, and reports
tests/                Unit and CLI tests
docs/                 Architecture, scoring, ethical use, troubleshooting
```

## Setup

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

On PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Environment Variables

Copy `.env.example` to `.env` and set values as needed:

```text
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_MODEL=claude-3-5-haiku-latest
SCORING_VERSION=v1
LOG_LEVEL=INFO
DEFAULT_OUTPUT_FORMAT=json
```

`ANTHROPIC_API_KEY` is only required for live Claude extraction. Dry-run mode works locally without a key.

## CLI Usage

```bash
python -m resume_screener.cli screen --job examples/job_description.txt --resume path/to/resume.pdf --output report.json
python -m resume_screener.cli screen --job examples/job_description.txt --resume path/to/resume.pdf --markdown report.md
python -m resume_screener.cli screen --job examples/job_description.txt --resume path/to/resume.pdf --dry-run
python -m resume_screener.cli validate-jd --job examples/job_description.txt
python -m resume_screener.cli extract-resume --resume path/to/resume.pdf
```

## Output

JSON reports include:

- Structured job profile
- Structured resume profile
- Overall score and tier
- Score breakdown
- Matched and missing skills
- Strengths, gaps, and job-relevant risk flags
- Human review reminder

Markdown reports include the same information in a review-friendly format. See `examples/sample_output.json` and `examples/sample_report.md`.

## Scoring Methodology

The default scoring model is intentionally simple and auditable:

- Required skills match: 40%
- Preferred skills match: 15%
- Experience match: 20%
- Domain relevance: 10%
- Education alignment: 5%
- Certifications: 5%
- Project relevance: 5%

Scores are technical fit estimates only. They are not hiring decisions and should be reviewed by a human.

## Claude API Notes

Claude is used only for structured extraction from resume and job description text. The API key is loaded from `ANTHROPIC_API_KEY`; no credentials are hardcoded. The client uses retries with exponential backoff and attempts to correct invalid JSON responses before failing with a clean error.

Tests mock or avoid the Claude client and do not call the real API.

## Ethical Use

Human review is required. This tool should not be used as the sole basis for hiring decisions, automated rejection, or ranking candidates without review.

Do not score or infer protected attributes such as age, gender, religion, ethnicity, nationality, marital status, disability, political views, or health status. Users are responsible for validating scoring criteria for fairness, job relevance, and compliance with applicable laws.

## Testing

```bash
pytest
```

## GitHub Push Commands

```bash
git init
git add .
git commit -m "initial commit"
git branch -M main
git remote add origin https://github.com/gharisj3/llm-resume-screener.git
git push -u origin main
```

If GitHub CLI is authenticated:

```bash
gh repo create gharisj3/llm-resume-screener --public --source=. --remote=origin --push
```

## License

MIT License. Do not commit real resumes, private candidate data, or API keys.
