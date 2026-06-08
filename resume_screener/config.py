"""Environment-backed configuration."""

from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    anthropic_model: str = os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
    scoring_version: str = os.getenv("SCORING_VERSION", "v1")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    default_output_format: str = os.getenv("DEFAULT_OUTPUT_FORMAT", "json")


def get_settings() -> Settings:
    return Settings()
