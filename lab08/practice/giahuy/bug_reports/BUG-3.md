# BUG-3: Grades from one class appear in another class

**Reported by:** student, 14 Oct
**Steps:**
```
a = add_grade("An", 8.0)      # new book for class A
b = add_grade("Binh", 6.0)    # new book for class B
print(b)
```
**Expected:** `{'Binh': [6.0]}`
**Actual:** `{'An': [8.0], 'Binh': [6.0]}` — An appears in class B's book.
# Gia Huy verification — 2026-12-04

Two calls without a supplied book returned the same dictionary containing both students.
Changed the default to `None` and create a fresh dictionary per omitted book.
`test_bug3_add_grade_new_book_each_time` checks contents and distinct object identity;
it failed on the shared default and passed after the fix. Explicit books remain mutable as intended.

