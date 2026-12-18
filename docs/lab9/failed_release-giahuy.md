# Lab 9 H1 — Simulate a failed release (Gia Huy)

Branch: `lab9/giahuy-hw`. Pull request: [#116](https://github.com/NewFace819/CS252---Lab3--Monolith/pull/116).

In [7c90f42](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/7c90f427b77e653111d10a1acfd06adc40c707ba), I deliberately changed the expected result of `format_sources([])` from an empty string to `"Sources:"` in my own test file. I opened the PR as a draft to observe CI without risking a merge.

| Question | Answer |
|---|---|
| Which job failed? At which step? | `test`, at **Unit and integration tests** (`pytest -q`); Ruff lint and format succeeded. The [red run #456](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50308312570) reported 1 failed, 495 passed. |
| Paste the key error line from the log | `FAILED tests/test_h1_giahuy.py::test_empty_sources_returns_empty_caption - AssertionError: assert '' == 'Sources:'` |
| Did the `docker` job run? Why / why not? | No. It was skipped because `docker` declares `needs: test` and the prerequisite job failed. |
| Could this change be merged with branch protection on? | No if `test` and `docker` are required status checks. The [current main ruleset](https://github.com/NewFace819/CS252---Lab3--Monolith/rules/25764451) requires one approving review but does not require those checks, so a non-draft approved PR might still be merged while red. |
| How did you fix it (commit link)? | Restored the expected empty string in [d46306c](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/d46306c327b6fb80ed8f721a2771fa77676841db). The implementation was already correct. [Green run #457](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50308575441) passed both jobs, with 496 tests passed, Ruff clean, both images built and API smoke tests successful. |

## CI evidence

Red run — test failed and Docker skipped:

![Red CI run #456](ci-red-giahuy.jpg)

Green run — test and Docker succeeded:

![Green CI run #457](ci-green-giahuy.jpg)

## Integration check

Ran `python scripts/check_lab9.py` against the actual Docker and CI configuration fetched from the fixed branch commit: **19 OK, 0 to fix**. No production code, Dockerfile or CI workflow was changed for H1.
