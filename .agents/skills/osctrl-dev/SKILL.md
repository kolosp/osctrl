---
name: osctrl-dev
description: Maintain and extend the osctrl autonomous OS-control agent. Use when changing its agent loop, action schema, model/thinking config, screenshot pipeline, or tests.
license: MIT
compatibility: Requires uv and Python 3.10+. The smoke test is headless-safe.
---

# osctrl development

osctrl loops: screenshot -> Gemini -> exactly one JSON action -> pyautogui ->
repeat. Keep that layering intact.

## Before you change anything

1. `main.py` (CLI/startup) -> `agent.py` (loop/prompt/parsing) ->
   `model.py` (Gemini/Mock) + `actions.py` (execution) +
   `screenshot.py` (capture/DPI) + `config.py` (env).
2. After edits, run `scripts/check.sh` from this skill directory.

## Hard invariants

- pyautogui is imported lazily in `actions._pyautogui()` only. Never import it
  at module top level — that breaks headless imports and CI. The dry-run path
  must not import it.
- Coordinates are normalized 0..1000. Map them through `ActionExecutor._px`,
  scaled by `sync_screen_size()` (pyautogui's space), never by mss pixels.
- `screenshot.enable_dpi_awareness()` must run before any capture/input on
  Windows.
- The model replies with exactly one JSON object; parse only with
  `extract_action()`.
- Thinking defaults to max: `thinking_level=high` for gemini-3,
  `thinking_budget=24576` for 2.5; `include_thoughts=False`. Do not set
  sampling params such as temperature.
- The stall guard (`--max-repeats`, exit code 3) must keep working.

## Adding an action

1. Add its JSON shape to `SYSTEM_PROMPT` in `agent.py`.
2. Handle it in `ActionExecutor.execute()` in `actions.py`, returning a short
   result string.
3. Report failures as a message; the agent feeds it back to the model.
4. Extend `tests/smoke_test.py` when parsing/logic is involved.
5. Run `scripts/check.sh`.

## Testing

- `uv run python tests/smoke_test.py` — required, headless.
- `uv run python main.py --demo --goal demo --immediate` — dry-run loop.
- Stub `capture_screenshot` and use `MockModel`; never require a display or
  API key.
