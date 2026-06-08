# Troubleshooting

## Missing Anthropic API Key

Use `--dry-run` for local testing without an API key. For live extraction, set `ANTHROPIC_API_KEY` in your environment or `.env` file.

## Invalid PDF

The resume input must be a readable PDF. If the file is damaged, encrypted, or not actually a PDF, the CLI returns a safe error.

## No Text Extracted From Scanned PDF

This project does not include OCR. Image-only scanned PDFs need to be converted to text outside this tool before screening.

## Claude Returns Invalid JSON

The Claude client requests JSON-only output and attempts correction twice. If validation still fails, inspect the input text and retry with a clearer job description or resume.

## Pydantic Validation Fails

Validation errors usually mean the extracted data does not match expected fields or score ranges. Check the schema in `resume_screener/schemas.py`.

## Job Description Too Vague

Add concrete required skills, preferred skills, responsibilities, years of experience, and domain terms. Vague descriptions produce weaker reports.

## Score Seems Too High Or Low

Review the extracted structured profiles first. If extraction is accurate but the score still feels wrong, adjust `WEIGHTS` in `resume_screener/scorer.py` and update `SCORING_VERSION`.

## Output File Permission Error

Write reports to a directory where your user account has permission, for example `outputs/report.json`.
