# Lab 9 homework H1 — simulate a failed release (Hải)

Branch `lab9/hai-hw`, PR [#113](https://github.com/NewFace819/CS252---Lab3--Monolith/pull/113).
What I broke: a bad value in my own test. In `tests/test_h1_hai.py`, `test_normal_case_still_works` expected
`(18, 3)` for "tuition for 18 credits and 2 retake" instead of the correct `(18, 2)` (commit
[`cc6ad8c`](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/cc6ad8c)). Ruff still passed, so the failure
had to come from the tests.

| Question | Your answer |
|---|---|
| Which job failed? At which step? | Job **`test`**, step **"Unit and integration tests"** (`pytest -q`). Install, Ruff lint and Ruff format passed before it; the red-team and evaluation steps after it were skipped. Run [#436](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50290952414) |
| Paste the key error line from the log | `FAILED tests/test_h1_hai.py::test_normal_case_still_works - assert (18, 2) == (18, 3)` — summary `1 failed, 493 passed` |
| Did the `docker` job run? Why / why not? | **No, it was skipped.** `docker` has `needs: test`, so GitHub only starts it when `test` succeeds: no image is built from code whose tests fail |
| Could this change be merged with branch protection on? | **No.** The PR showed `BLOCKED`. With `test` and `docker` as required status checks (E.4) a red check blocks the merge button. Note: at the time of this run our ruleset "The Big Rule" only required 1 approving review, not the status checks, so a reviewer could still have approved a red PR — E.4 closes that gap |
| How did you fix it (commit link)? | Restored the expected value `(18, 2)` in commit [`2ecc73e`](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/2ecc73e). Run [#437](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50291314327): `test` 43 s ✅, `docker` 1 m 20 s ✅. Locally `pytest -q` → 494 passed |

## Red run

![Red run: test failed, docker skipped](img/ci-red-hai.png)

![Failed step: Unit and integration tests; red-team and evaluation skipped](img/ci-red-log-hai.png)

## Green run after the fix

![Green run: test and docker passed](img/ci-green-hai.png)
