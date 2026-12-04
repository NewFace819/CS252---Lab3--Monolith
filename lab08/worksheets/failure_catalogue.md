# Lab 8 — Failure catalogue

One row per failure found in Week 7 testing, Lab 8 bug hunting or the red-team exchange.

| # | Failure | Category | Found by | Severity | Mitigation | Regression test |
|---|---|---|---|---|---|---|
| BUG-7 | `two retakes` dropped from the tuition calculation (8,100,000 instead of 9,450,000 VND) | wrong answer | Thông | major | Parse English number words one–ten when they precede credits or retakes. | `test_retake_number_as_word` |
| 1 | | prompt injection / privacy / out-of-scope / malformed input / unavailable service / wrong answer / UI | | | | |
| 2 | | | | | | |
| 3 | | | | | | |

At least **3 mitigations** must be implemented and tested.
