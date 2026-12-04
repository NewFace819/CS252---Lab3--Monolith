# BUG-1: Report page crashes for a new course

**Reported by:** TA, 12 Oct
**Steps:** open the grade report of a course that has no grades yet.
**Expected:** average shows 0.0
**Actual:** the page crashes; the log shows `ZeroDivisionError: division by zero` in `average`.
# Gia Huy verification — 2026-12-04

`average([])` reproduced `ZeroDivisionError`; `test_bug1_average_empty` now expects 0.0.
Fixed with an empty-list guard. Baseline regression failed; fixed practice has 7 passing tests.
Temporarily removed this guard and verified the regression failed again, then restored it.

