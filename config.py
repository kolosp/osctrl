"""Configuration helpers: API key / model / thinking settings.

Values come from environment variables or a .env file in the working directory.
"""

from __future__ import annotations

import os
from pathlib import Path

# The current "Flash Lite" model id. Override with GEMINI_MODEL if Google
# changes the naming (older id: gemini-2.5-flash-lite).
DEFAULT_MODEL = "gemini-3.5-flash-lite"

# Max reasoning. Gemini 3.x takes a "thinking level" (high = max); the 2.5
# family takes a numeric "thinking budget" (24576 is the max for Flash /
# Flash-Lite). Flash-Lite especially needs thinking cranked up to be useful.
DEFAULT_THINKING_LEVEL = "high"
DEFAULT_THINKING_BUDGET = 24576


def _load_dotenv(path: Path | None = None) -> None:
    """Load KEY=VALUE pairs from a .env file without an extra dependency.

    Real environment variables always win over .env values.
    """
    env_path = path or (Path.cwd() / ".env")
    if not env_path.exists():
        return

    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        os.environ.setdefault(key, value)


def load_api_key() -> str | None:
    _load_dotenv()
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")


def load_model() -> str:
    _load_dotenv()
    return os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)


def load_thinking_level() -> str | None:
    _load_dotenv()
    return os.environ.get("GEMINI_THINKING_LEVEL") or None


def load_thinking_budget() -> int | None:
    _load_dotenv()
    raw = os.environ.get("GEMINI_THINKING_BUDGET")
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def default_thinking_for(model: str) -> tuple[str | None, int | None]:
    """Return the max-thinking ``(level, budget)`` appropriate for ``model``."""
    if model.startswith("gemini-3"):
        return DEFAULT_THINKING_LEVEL, None
    return None, DEFAULT_THINKING_BUDGET
