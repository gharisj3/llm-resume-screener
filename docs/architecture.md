# Architecture

`llm-resume-screener` is a small CLI pipeline with no frontend and no database.

```text
Job Description File
  -> JD Parser
  -> Claude Structured Extraction
  -> JobDescriptionProfile

PDF Resume
  -> Resume Text Extractor
  -> Claude Structured Extraction
  -> ResumeProfile

JobDescriptionProfile + ResumeProfile
  -> Pydantic Validation
  -> Scoring Engine
  -> ScreeningReport
  -> JSON / Markdown Report
```

## Components

`resume_screener/cli.py` handles command parsing and routes work to the parser, PDF reader, extraction client, scorer, and report writer.

`resume_screener/pdf_reader.py` extracts embedded text from PDF resumes using `pypdf`. It does not perform OCR, so scanned image-only resumes return a clean error.

`resume_screener/jd_parser.py` loads UTF-8 job descriptions, normalizes text, and performs basic validity checks before extraction.

`resume_screener/claude_client.py` optionally calls Claude for structured extraction. It loads the API key from environment variables only, retries transient failures, and validates returned JSON against Pydantic schemas.

`resume_screener/schemas.py` defines the strict structured data contract.

`resume_screener/scorer.py` computes an explainable technical fit estimate from validated data.

`resume_screener/report.py` renders JSON and Markdown outputs.

## Data Handling

The tool does not store data in a database. It reads local input files and writes local report files only when requested. Real resumes, PDFs, API keys, and candidate data should not be committed to version control.
