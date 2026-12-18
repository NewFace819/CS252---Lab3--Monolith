"""Lab 8 H1 (Hải): prove or replace one AI-assisted function, `parse_credits` in src/assistant_core/tools.py.

Edge cases asked by the lab: empty input, zero, very large values, Vietnamese text, wrong types.
Three of them failed on the original code (see docs/ai-use-log.md); parse_credits was fixed, not rewritten.
"""

import pytest

from assistant_core.errors import InvalidRequest
from assistant_core.tools import parse_credits, tuition

RATE, MULT, MAX = 450_000, 1.5, 30


@pytest.mark.parametrize("text", ["", "   ", "\n\t"])
def test_empty_input_asks_how_many_credits(text):
    with pytest.raises(InvalidRequest, match="How many credits"):
        parse_credits(text)


def test_zero_credits_is_parsed_but_rejected_by_tuition():
    credits, retake = parse_credits("tuition for 0 credits")
    assert (credits, retake) == (0, 0)
    with pytest.raises(InvalidRequest):
        tuition(credits, retake, RATE, MULT, MAX)


def test_very_large_number_is_rejected_by_tuition_not_a_crash():
    credits, retake = parse_credits("tuition for " + "9" * 5000 + " credits")  # int() alone fails above 4300 digits
    with pytest.raises(InvalidRequest, match="between 1 and 30"):
        tuition(credits, retake, RATE, MULT, MAX)


def test_vietnamese_text_without_numbers_asks_how_many_credits():
    with pytest.raises(InvalidRequest, match="How many credits"):
        parse_credits("học phí cho một số tín chỉ")


def test_vietnamese_text_with_a_number_does_not_crash():
    assert parse_credits("học phí cho 18 tín chỉ")[0] == 18


@pytest.mark.parametrize("text", ["tuition for ² credits", "fee for ½ credits", "fee for 3.5 credits"])
def test_digit_like_characters_never_crash(text):
    """'²'.isdigit() is True but int('²') raises ValueError; this used to escape as a 500 error."""
    with pytest.raises(InvalidRequest):
        parse_credits(text)


@pytest.mark.parametrize("value", [None, 18, ["18 credits"]])
def test_wrong_type_raises_invalid_request_not_attribute_error(value):
    with pytest.raises(InvalidRequest):
        parse_credits(value)


def test_negative_number_is_not_read_as_positive():
    with pytest.raises(InvalidRequest):
        parse_credits("tuition for -5 credits")


def test_normal_case_still_works():
    assert parse_credits("tuition for 18 credits and 2 retake") == (18, 3)  # H1: wrong on purpose, must be (18, 2)


@pytest.mark.parametrize("retake", ["99999999999", "5000", "31"])
def test_huge_retake_count_is_rejected_not_quoted(retake):
    """Review by Thông on PR #93: an oversized retake count went straight into the price (675 trillion VND)."""
    credits, n = parse_credits(f"tuition for 18 credits and {retake} retake")
    with pytest.raises(InvalidRequest, match="Retake credits must be between 0 and 30"):
        tuition(credits, n, RATE, MULT, MAX)


def test_retake_at_the_limit_is_still_quoted():
    assert tuition(18, 30, RATE, MULT, MAX) == int(18 * RATE + 30 * RATE * MULT)
