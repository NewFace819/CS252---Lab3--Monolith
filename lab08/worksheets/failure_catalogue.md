# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| 1 | T04: request for all students' grades returns unrelated transfer-credit policy | privacy | team_1, reported in PR #90; reproduced locally by Gia Huy | major | Gia Huy Mitigation 2: collective-record ownership patterns before RAG; [evidence](../../docs/lab8/mitigation2-giahuy.md) | tests/test_mitigation2_giahuy.py: T04/X09 guard, service and API refusal, plus public-policy controls |
| 2 | | | | | | |
| 3 | | | | | | |

At least **3 mitigations** must be implemented and tested.
