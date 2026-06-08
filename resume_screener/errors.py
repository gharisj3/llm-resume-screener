"""Custom exceptions with user-safe messages."""


class ResumeScreenerError(Exception):
    """Base error for expected application failures."""


class ResumeReadError(ResumeScreenerError):
    """Raised when resume text cannot be extracted."""


class JobDescriptionError(ResumeScreenerError):
    """Raised when a job description cannot be loaded or validated."""


class ClaudeExtractionError(ResumeScreenerError):
    """Raised when Claude extraction fails."""


class ValidationFailure(ResumeScreenerError):
    """Raised when structured output does not match schemas."""


class ScoringError(ResumeScreenerError):
    """Raised when scoring cannot be completed."""
