# Lab 8 — Gia Huy's Part E regression reports

Found locally on 2026-12-04 against starter commit `c33e9c1`. These are newly found
client-response bugs, using the assignment's alternative to Lab 7 observations.
The Lab 7 multi-question observation belongs to Hoang Anh's Mitigation 3; this PR
does not implement that feature or claim another participant observation.

All requests below use `httpx.MockTransport`, never another team's server.

## GH-1 — HTTP 200 containing non-JSON crashes the chat client

- Found by: Gia Huy / Codex-assisted local reproduction; severity: major; layer: UI/client.
- Reproduce: mock `/v1/chat` as HTTP 200 with body `temporarily unavailable` and
  content type `text/html`; call `AssistantClient.ask("hi", "test-session")`.
- Expected: a failed `ChatResult` with a retry action, leaving the page usable.
- Before: `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)`.
- Cause: `r.json()` was outside response-validation error handling.
- Fix: catch JSON decoding errors and return a fixed, payload-free message.
- Regression: `test_non_json_success_response_returns_retryable_error`.

## GH-2 — Missing request ID raises KeyError

- Found by: Gia Huy / Codex-assisted local reproduction; severity: major; layer: UI/client.
- Reproduce: mock HTTP 200 JSON `{"answer":"Hello","intent":"greeting"}` and call `ask`.
- Expected: reject an incomplete chat response without crashing or creating feedback controls.
- Before: `KeyError: 'request_id'`.
- Cause: required fields were read without checking the response contract.
- Fix: validate the JSON object and required string fields, including a nonempty request ID.
- Regression: `test_missing_request_id_does_not_crash_chat`.

## GH-3 — Invalid source entries are passed to source formatting

- Found by: Gia Huy / Codex-assisted local reproduction; severity: major; layer: UI/client.
- Reproduce: mock HTTP 200 JSON containing answer/intent/request_id and `"sources":[null]`.
- Expected: a failed `ChatResult`, so source rendering does not receive invalid entries.
- Before: `ChatResult(ok=True, sources=[None], ...)`; the test fails at `assert not result.ok`.
- Cause: source container/entry types were not checked before the UI used `id` and `title`.
- Fix: require a list of objects with string ID/title; also validate consumed optional flags/path.
- Regression: `test_invalid_source_entries_are_rejected_before_ui_formatting`.

## Evidence and verification

The three tests in `tests/test_my_regressions_giahuy.py` first ran on `c33e9c1`:
**3 failed** with the errors above. After the client fix: **3 passed**.
The code never imports backend models into the UI and does not echo bad responses in errors.
The source error uses a generic retry message, not an assertion about why the server failed.

Fix commit: [4d02029](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/4d020292f128bfad848cc0a1567866f5b476d371).
Re-run: `python -m pytest -q tests/test_my_regressions_giahuy.py`.

These client mitigations are Part E. They are not presented as Mitigation 2 or a
team_1 finding; those tasks require the incoming report.
