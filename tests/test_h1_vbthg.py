import pytest

from lab08.practice.vbthg.grades_utils import average


def test_empty_list_has_zero_average():
    assert average([]) == 0.0


def test_zero_is_included_in_average():
    assert average([0.0, 10.0]) == 5.0


def test_large_finite_scores_have_finite_average():
    assert average([1e308, 1e308]) == 1e308


def test_vietnamese_text_is_not_a_score():
    with pytest.raises(TypeError):
        average(["chưa có điểm"])


def test_missing_grade_is_not_a_score():
    with pytest.raises(TypeError):
        average([8.0, None])
