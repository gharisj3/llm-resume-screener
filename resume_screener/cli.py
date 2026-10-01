"""Command-line interface for resume screening."""

from __future__ import annotations

import argparse
import sys

from .claude_client import ClaudeExtractor, sample_job_profile, sample_resume_profile
from .config import get_settings
from .errors import ResumeScreenerError
from .jd_parser import load_job_description
from .pdf_reader import extract_text_from_pdf
from .report import report_to_json, report_to_markdown, save_json_report, save_markdown_report
from .schemas import ScreeningReport
from .scorer import score_candidate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resume-screener", description="Human-assistive resume screening CLI."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    screen = subparsers.add_parser(
        "screen", help="Generate a JSON and/or Markdown screening report."
    )
    screen.add_argument("--job", required=True, help="Path to job description text file.")
    screen.add_argument("--resume", required=True, help="Path to resume PDF file.")
    screen.add_argument("--output", help="Write JSON report to this path.")
    screen.add_argument("--markdown", help="Write Markdown report to this path.")
    screen.add_argument(
        "--dry-run", action="store_true", help="Use bundled sample structured data; no API call."
    )

    validate = subparsers.add_parser(
        "validate-jd", help="Validate and normalize a job description text file."
    )
    validate.add_argument("--job", required=True)

    extract = subparsers.add_parser(
        "extract-resume", help="Extract readable text from a resume PDF."
    )
    extract.add_argument("--resume", required=True)

    return parser


def run_screen(args: argparse.Namespace) -> int:
    settings = get_settings()
    if args.dry_run:
        job_profile = sample_job_profile()
        resume_profile = sample_resume_profile()
    else:
        job_text = load_job_description(args.job)
        resume_text = extract_text_from_pdf(args.resume)
        extractor = ClaudeExtractor(settings)
        job_profile = extractor.extract_job_description(job_text)
        resume_profile = extractor.extract_resume(resume_text)

    candidate_score = score_candidate(job_profile, resume_profile)
    screening_report = ScreeningReport(
        job_profile=job_profile,
        resume_profile=resume_profile,
        candidate_score=candidate_score,
        scoring_version=settings.scoring_version,
    )

    wrote_file = False
    if args.output:
        save_json_report(screening_report, args.output)
        print(f"JSON report written to {args.output}")
        wrote_file = True
    if args.markdown:
        save_markdown_report(screening_report, args.markdown)
        print(f"Markdown report written to {args.markdown}")
        wrote_file = True
    if not wrote_file:
        if settings.default_output_format.lower() == "markdown":
            print(report_to_markdown(screening_report))
        else:
            print(report_to_json(screening_report))
    return 0


def run_validate_jd(args: argparse.Namespace) -> int:
    text = load_job_description(args.job)
    print(f"Job description is readable ({len(text)} characters).")
    return 0


def run_extract_resume(args: argparse.Namespace) -> int:
    print(extract_text_from_pdf(args.resume))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "screen":
            return run_screen(args)
        if args.command == "validate-jd":
            return run_validate_jd(args)
        if args.command == "extract-resume":
            return run_extract_resume(args)
        parser.error("Unknown command.")
        return 2
    except ResumeScreenerError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
