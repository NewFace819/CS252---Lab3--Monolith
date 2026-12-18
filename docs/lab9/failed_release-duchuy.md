# Lab 9 homework — simulate a failed release (Đức Huy)

1. Branch: `lab9/duchuy-hw` (PR [#115](https://github.com/NewFace819/CS252---Lab3--Monolith/pull/115)).
2. Intentional break, commit [`3b3ccfd`](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/3b3ccfd54d46c89e05c959d0ea336e03ffede851): added a test to `tests/test_h1_duchuy.py` that expects one working day after Friday 2026-11-20 to be Saturday, as if the deadline code counted weekends.
3. Opened the pull request and watched GitHub Actions: [red run](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50299393409).

| Question | Your answer |
|---|---|
| Which job failed? At which step? | Job `test`, step **Unit and integration tests** (`pytest -q`): 1 failed, 495 passed. Ruff lint and format had passed. |
| Paste the key error line from the log | `FAILED tests/test_h1_duchuy.py::test_one_working_day_after_friday_skips_the_weekend - assert datetime.date(2026, 11, 23) == datetime.date(2026, 11, 21)` |
| Did the `docker` job run? Why / why not? | No, it was skipped: `ci.yml` declares `needs: test` for `docker`, so no image is built from code whose tests fail. |
| Could this change be merged with branch protection on? | With `test` and `docker` set as required status checks, no. Today the ruleset on `main` only requires one approving review and lists no required status check, so an approved PR could still be merged while red. |
| How did you fix it (commit link)? | Changed the expected date to Monday 2026-11-23 in [`61c022e`](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/61c022ecbfcf0cc46b9fceb4b0b9b7f87b579910); the code was right. `test` and `docker` then [passed](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50299675003). |

## Screenshots

Red run (before the fix):

![red run: test failed, docker skipped](img/ci-red-duchuy.png)

Green run (after the fix):

![green run: test and docker passed](img/ci-green-duchuy.png)
