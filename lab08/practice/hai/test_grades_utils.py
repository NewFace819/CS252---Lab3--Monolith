"""Happy-path tests — they all pass, yet the module has three bugs. Add your regression tests below."""
from grades_utils import add_grade, average, letter, top_n


def test_average_happy():
    assert average([8, 9, 10]) == 9.0


def test_top_n_happy():
    assert top_n({"An": 9, "Binh": 7, "Chi": 8}, 3)[0] == "An"


def test_add_grade_happy():
    assert add_grade("An", 8.0, {}) == {"An": [8.0]}


def test_letter():
    assert [letter(x) for x in (9, 7.5, 6, 4.5, 2)] == ["A", "B", "C", "D", "F"]


# ---- your regression tests (one per bug report) -----------------------------
def test_bug1_average_empty():
    """BUG-1: an empty course crashed the report page with ZeroDivisionError."""
    assert average([]) == 0.0


def test_bug2_top_n_returns_n():
    """BUG-2: top_n(scores, 3) returned 2 names and top_n(scores, 1) returned none."""
    scores = {f"S{i:02d}": i for i in range(10)}
    assert len(top_n(scores, 3)) == 3
    assert top_n(scores, 1) == ["S09"]


def test_bug3_add_grade_new_book_each_time():
    """BUG-3: grades of class A leaked into class B through a shared default dict."""
    add_grade("An", 8.0)
    assert add_grade("Binh", 6.0) == {"Binh": [6.0]}
