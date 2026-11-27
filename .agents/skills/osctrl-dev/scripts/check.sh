#!/usr/bin/env bash
# Run osctrl's required checks from anywhere in the repo.
set -euo pipefail

root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$root"

uv sync
uv run python -m compileall -q -x '\.venv' .
uv run python tests/smoke_test.py
