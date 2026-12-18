"""Lab 8 H1 (Đức Huy): edge-case tests for AI-written code.

Function under test: the exam-absence deadline helpers in src/assistant_core/tools.py (parse_date,
working_days_limit, add_working_days). Claude Code wrote their first draft for Lab 3 H1 (docs/ai-use-log.md,
2026-11-06). The happy path was tested then; these tests cover input that is empty, 0, very large, Vietnamese, or
of the wrong type.

Before the fix, 18 of these tests failed. The worst: "I missed my final exam on 9999-12-30" crashed /v1/chat with
500 (OverflowError in add_working_days), and add_working_days(start, 10**7) looped ten million times before
crashing. 3.5 working days was silently counted as 4.
"""

from datetime import date, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from assistant_api.db import Repository, init_db, make_engine
from assistant_api.main import create_app
from assistant_core.config import Settings
from assistant_core.errors import InvalidRequest
from assistant_core.service import _with_deadline_text, build_service
from assistant_core.tools import add_working_days, parse_date, working_days_limit

DATA = Path(__file__).resolve().parents[1] / "data"
FRI, SAT, SUN = date(2026, 11, 20), date(2026, 11, 21), date(2026, 11, 22)
RULE = "Students absent from a final exam must submit a medical certificate within 3 working days."


def reference_add_working_days(start: date, days: int) -> date:
    """The obvious day-by-day version, used only as an oracle for the faster implementation."""
    current = start
    while days > 0:
        current += timedelta(days=1)
        if current.weekday() < 5:
            days -= 1
    return current


@pytest.fixture(scope="module")
def api():
    settings = Settings(data_dir=DATA, kb_dir=DATA / "kb", llm_provider="stub")
    engine = make_engine("sqlite://")
    init_db(engine)
    app = create_app(settings, build_service(settings), repo=Repository(engine, "h1"))
    return TestClient(app, raise_server_exceptions=False)


# ---- 1. empty ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("text", ["", "   ", "no date here"])
def test_empty_or_dateless_text_gives_no_date(text):
    assert parse_date(text) is None


def test_empty_rule_has_no_limit():
    assert working_days_limit("") is None


def test_empty_question_adds_no_deadline():
    assert _with_deadline_text("answer", "", RULE) == "answer"


# ---- 2. zero ----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("start", [FRI, SAT, SUN])
def test_zero_working_days_is_the_start_date_itself(start):
    assert add_working_days(start, 0) == start


def test_rule_with_zero_days_gives_the_exam_date():
    assert working_days_limit("within 0 working days") == 0
    assert "Deadline: Friday 2026-11-20" in _with_deadline_text("a", "exam on 2026-11-20", "within 0 working days")


def test_date_zero_is_not_a_date():
    assert parse_date("exam on 0000-00-00") is None


# ---- 3. very large ----------------------------------------------------------------------------------------------


def test_far_future_exam_date_does_not_crash_the_api(api):
    r = api.post("/v1/chat", json={"message": "I was sick and missed my final exam on 9999-12-30"})
    assert r.status_code == 200
    assert "Deadline" not in r.json()["answer"]  # no deadline beyond year 9999, but still an answer


def test_deadline_past_year_9999_is_a_clear_error_not_overflow():
    with pytest.raises(InvalidRequest):
        add_working_days(date(9999, 12, 30), 3)


def test_huge_number_of_days_fails_fast():
    with pytest.raises(InvalidRequest):
        add_working_days(FRI, 10**7)  # the old loop ran 14 million iterations, then OverflowError
    with pytest.raises(InvalidRequest):
        add_working_days(FRI, 10**30)


def test_huge_limit_in_a_rule_text_does_not_crash():
    rule = "within 99999999999999999999 working days"
    assert _with_deadline_text("answer", "exam on 2026-11-20", rule) == "answer"


def test_large_but_valid_count_matches_the_day_by_day_oracle():
    assert add_working_days(FRI, 250_000) == reference_add_working_days(FRI, 250_000)


@pytest.mark.parametrize("offset", range(14))  # every weekday and weekend day as a start
def test_fast_version_matches_oracle_for_every_start_day(offset):
    start = date(2026, 11, 16) + timedelta(days=offset)
    for days in range(0, 41):
        assert add_working_days(start, days) == reference_add_working_days(start, days), (start, days)


# ---- 4. Vietnamese ----------------------------------------------------------------------------------------------


def test_vietnamese_sentence_with_iso_date():
    assert parse_date("Em bị ốm nên vắng thi cuối kỳ ngày 2026-11-20 ạ") == FRI


def test_vietnamese_day_month_year_is_not_guessed():
    # Only YYYY-MM-DD is supported; 20/11/2026 gives no exact date rather than a wrong one.
    assert parse_date("Em vắng thi ngày 20/11/2026") is None


def test_vietnamese_rule_without_english_limit_has_no_limit():
    assert working_days_limit("nộp giấy trong vòng 3 ngày làm việc") is None


def test_vietnamese_question_through_the_service_gets_the_deadline():
    answer = _with_deadline_text("Theo 7.2:", "Em vắng thi ngày 2026-11-20, hạn nộp là khi nào?", RULE)
    assert answer.endswith("Deadline: Wednesday 2026-11-25 (3 working days after 2026-11-20).")


# ---- 5. wrong type ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("value", [None, 20261120, b"2026-11-20", ["2026-11-20"]])
def test_parse_date_wrong_type_gives_none(value):
    assert parse_date(value) is None


@pytest.mark.parametrize("value", [None, 3, b"within 3 working days"])
def test_working_days_limit_wrong_type_gives_none(value):
    assert working_days_limit(value) is None


@pytest.mark.parametrize("days", ["3", 3.5, True, None, -1])
def test_add_working_days_rejects_non_integer_or_negative_days(days):
    with pytest.raises(InvalidRequest):
        add_working_days(FRI, days)


@pytest.mark.parametrize("start", [None, "2026-11-20", 20261120])
def test_add_working_days_rejects_a_start_that_is_not_a_date(start):
    with pytest.raises(InvalidRequest):
        add_working_days(start, 3)


def test_one_working_day_after_friday_skips_the_weekend():
    assert add_working_days(FRI, 1) == date(2026, 11, 23)
