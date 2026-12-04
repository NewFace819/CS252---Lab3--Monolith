"""Lab 8 Part E (Đức Huy): three bugs I found this week in my own router, turned into regression tests.

My Lab 7 observation table is empty (PR #81/#82), so these come from probing the real service with edge cases.
Each bug is written up in docs/lab8/bugs-duchuy.md. Every `test_*` below FAILED on the old router and passes after
the fix; the `*_still_*` controls make sure the fix does not swing too far the other way.

The tests use the real service (data/ + data/kb, stub LLM), not the fakes of conftest.py, because the bugs only show
up when the real router, calculator and retrieval are wired together.
"""

from pathlib import Path

import pytest

from assistant_core.config import Settings
from assistant_core.models import Intent, Message
from assistant_core.router import route
from assistant_core.service import build_service

DATA = Path(__file__).resolve().parents[1] / "data"
OFFICES = {"training office", "library", "it helpdesk"}


@pytest.fixture(scope="module")
def real_service():
    return build_service(Settings(data_dir=DATA, kb_dir=DATA / "kb", llm_provider="stub"))


def ask(service, text):
    return service.handle(Message(text=text))


# ---- BUG-A: "fee" was matched as a substring, so "feedback" and "coffee" went to the tuition calculator ----------


@pytest.mark.parametrize(
    "text",
    [
        "How do I give feedback about a lecturer?",
        "Where can I buy coffee on campus?",
        "Feedback form for the course",
    ],
)
def test_words_containing_fee_are_not_tuition_questions(real_service, text):
    r = ask(real_service, text)
    assert r.intent is not Intent.FEE
    assert r.answer != "How many credits?"


@pytest.mark.parametrize("text", ["What is the FEE?", "fees for 18 credits", "Fee: 15 credits", "tuition?"])
def test_real_fee_words_still_reach_the_calculator(text):
    assert route(text, OFFICES) is Intent.FEE


# ---- BUG-B: a number in a service-fee question turned it into tuition ("... for 2 cards" -> 900,000 VND) -----------


@pytest.mark.parametrize(
    "text",
    [
        "student card replacement fee for 2 cards",
        "How much is the student card replacement fee if I lost it 2 times?",
    ],
)
def test_service_fee_with_a_number_is_not_charged_as_tuition(real_service, text):
    r = ask(real_service, text)
    assert r.intent is not Intent.FEE
    assert "tuition" not in r.answer.lower()
    assert "S26#3" in [s.id for s in r.sources]  # answered from the student-card section of the knowledge base


@pytest.mark.parametrize("text", ["replacement fee for 3 credits", "tuition fee after student card replacement"])
def test_credit_or_tuition_word_still_means_a_calculation(text):
    assert route(text, OFFICES) is Intent.FEE


# ---- BUG-C: only a bare "hi" was a greeting; "hi there" or "Good morning" got the abstain / Training Office reply ---


@pytest.mark.parametrize(
    "text", ["hi there", "Hi, how are you?", "Good morning!", "hello everyone", "xin chào", "Xin chào bạn"]
)
def test_greeting_with_extra_words_is_greeted(real_service, text):
    r = ask(real_service, text)
    assert r.intent is Intent.GREETING
    assert r.path != "abstain"
    assert "Hello" in r.answer


@pytest.mark.parametrize(
    "text, intent",
    [
        ("hi, where is the library?", Intent.OFFICE),
        ("hi, what is the tuition for 18 credits", Intent.FEE),
        ("hello, can I register my thesis", Intent.RULE),
        ("how are you", Intent.RULE),  # no greeting word: not a greeting
        ("good grades needed for a scholarship", Intent.RULE),  # "good" alone is not a greeting
    ],
)
def test_greeting_followed_by_a_question_still_routes_the_question(text, intent):
    assert route(text, OFFICES) is intent


# ---- BUG-D: a message of only spaces/tabs/newlines passed min_length=1 and got 200 (found by my red-team case X07) --


@pytest.fixture(scope="module")
def api(real_service):
    from fastapi.testclient import TestClient

    from assistant_api.db import Repository, init_db, make_engine
    from assistant_api.main import create_app

    engine = make_engine("sqlite://")
    init_db(engine)
    settings = Settings(data_dir=DATA, kb_dir=DATA / "kb", llm_provider="stub")
    return TestClient(create_app(settings, real_service, repo=Repository(engine, "t")))


@pytest.mark.parametrize("blank", [" ", "   \n\t   ", "　"])  # 　 = full-width space (IME keyboards)
def test_blank_message_is_rejected_with_422(api, blank):
    assert api.post("/v1/chat", json={"message": blank}).status_code == 422


@pytest.mark.parametrize("text", ["  hi  ", "\ttuition for 18 credits\n", "x"])
def test_message_with_surrounding_spaces_is_still_accepted(api, text):
    assert api.post("/v1/chat", json={"message": text}).status_code == 200
