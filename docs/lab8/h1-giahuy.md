# Lab 8 H1 — Testing an AI-written helper (Gia Huy)

Function: `ui.logic.format_sources`, retained from the Codex-assisted Lab 7 L1
implementation recorded in `docs/ai-use-log.md` (2026-11-27, Gia Huy core).

`tests/test_h1_giahuy.py` covers the five required input categories:

- Empty: `[]` gives the empty caption.
- Zero: `0` is an invalid container, not an empty source list.
- Very large: 10,000 references are formatted without losing entries.
- Vietnamese: `Thay thẻ sinh viên` preserves Unicode exactly.
- Wrong types/shapes: `None`, string, dict instead of list, null entries, missing title
  and numeric IDs are rejected with explicit errors.

Before the fix: **3 passed, 7 failed**. `0`/`None` silently returned an empty caption;
other invalid entries raised incidental errors or formatted invalid IDs.
After adding container/entry validation: **10 passed**.
Valid backend source lists retain the same output. This is helper-contract testing;
the client separately rejects invalid HTTP responses before rendering.

Re-run: `python -m pytest -q tests/test_h1_giahuy.py`.
