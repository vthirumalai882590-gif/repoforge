"""Configuration and runtime capability detection for RepoForge 3.0."""

from dataclasses import dataclass
import os
from pathlib import Path


BACKEND_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_REPOS_DIR = BACKEND_ROOT / "sample_repos"
WORKSPACES_DIR = BACKEND_ROOT / "workspaces"
CACHE_DIR = WORKSPACES_DIR / "env_cache"
JOBS_DIR = WORKSPACES_DIR / "jobs"


@dataclass(frozen=True)
class RuntimeSettings:
    gemini_api_key: str | None
    openai_api_key: str | None
    groq_api_key: str | None
    default_llm_provider: str
    harbor_version: str = "0.25.x"

    @property
    def llm_available(self) -> bool:
        return bool(self.gemini_api_key or self.openai_api_key or self.groq_api_key)


def get_settings() -> RuntimeSettings:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    JOBS_DIR.mkdir(parents=True, exist_ok=True)
    gemini = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    openai = os.getenv("OPENAI_API_KEY")
    groq = os.getenv("GROQ_API_KEY")
    provider = "gemini" if gemini else ("openai" if openai else ("groq" if groq else "deterministic_ast"))
    return RuntimeSettings(
        gemini_api_key=gemini,
        openai_api_key=openai,
        groq_api_key=groq,
        default_llm_provider=provider,
    )
