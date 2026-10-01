from resume_screener.claude_client import JD_SCHEMA_HINT, ClaudeExtractor
from resume_screener.errors import ValidationFailure
from resume_screener.schemas import JobDescriptionProfile


class FixtureExtractor(ClaudeExtractor):
    def __init__(self, responses: list[str]) -> None:
        self.responses = iter(responses)
        self.prompts: list[str] = []

    def _message(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return next(self.responses)


def test_malformed_first_response_is_corrected_without_network_call() -> None:
    extractor = FixtureExtractor(
        [
            "not JSON",
            '{"role_title":"Python Engineer","required_skills":["Python"]}',
        ]
    )

    profile = extractor._extract(
        "Python role", JD_SCHEMA_HINT, JobDescriptionProfile, "job description profile"
    )

    assert profile.role_title == "Python Engineer"
    assert len(extractor.prompts) == 2
    assert "not JSON" in extractor.prompts[1]


def test_repeated_malformed_output_fails_closed() -> None:
    extractor = FixtureExtractor(["bad 1", "bad 2", "bad 3"])

    try:
        extractor._extract(
            "Python role", JD_SCHEMA_HINT, JobDescriptionProfile, "job description profile"
        )
    except ValidationFailure as exc:
        assert "after correction attempts" in str(exc)
    else:
        raise AssertionError("Invalid structured output should be rejected")
