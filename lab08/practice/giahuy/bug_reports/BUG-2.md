# BUG-2: "Top 3" shows only 2 students

**Reported by:** lecturer, 13 Oct
**Steps:** call `top_n(scores, 3)` for a class of 10 students.
**Expected:** 3 names
**Actual:** 2 names. With `top_n(scores, 1)` the list is empty.
# Gia Huy verification — 2026-12-04

`top_n({"An": 9, "Binh": 7, "Chi": 8}, 2)` returned only `["An"]`.
Changed slice `[:n - 1]` to `[:n]`; `test_bug2_top_n_returns_n` expects `["An", "Chi"]`.
Test failed before the fix and passed afterward; ordering/tie behavior is retained.

