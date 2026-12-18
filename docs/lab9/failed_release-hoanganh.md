# Lab 9 homework — simulate a failed release (Từ Hoàng Anh)

1. Branch: `lab9/hoanganh-hw` (PR [#112](https://github.com/NewFace819/CS252---Lab3--Monolith/pull/112)).
2. Intentional break: changed the expected value in `tests/test_h1_hoanganh.py::test_add_happy_path` from `5.5` to `999.0`.
3. Opened PR #112 and watched GitHub Actions run ([red run #50287676698](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50287676698)).

| Question | Your answer |
|---|---|
| Which job failed? At which step? | Job **`test`**, at step **`Unit and integration tests`** (`pytest -q`). |
| Paste the key error line from the log | `FAILED tests/test_h1_hoanganh.py::test_add_happy_path - AssertionError: assert {'sum': 5.5} == {'sum': 999.0}` |
| Did the `docker` job run? Why / why not? | **No — it was skipped.** In `.github/workflows/ci.yml`, `docker` declares `needs: test`, so GitHub Actions does not spend time building or smoke-testing Docker images when unit tests fail. |
| Could this change be merged with branch protection on? | **No.** At the time of the run, PR #112 was `BLOCKED` because the `main` ruleset ("The Big Rule") requires 1 approving review (required status checks `test` and `docker` from E.4 were not enabled yet). Once `test` and `docker` are enabled as required status checks, a red check also blocks the merge even after approval. |
| How did you fix it (commit link)? | Restored the expected value to `5.5` in [`9f6fb8a`](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/9f6fb8afcdf61e1362bbc8c97cd7076afd68a143), after which both `test` and `docker` passed. |

## Screenshots

| Red run (before fix) | Green run (after fix) |
|---|---|
| ![red run](img/ci-red-hoanganh.png) | ![green run](img/ci-green-hoanganh.png) |
