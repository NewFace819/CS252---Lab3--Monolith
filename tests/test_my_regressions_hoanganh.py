"""Lab 8 Part E (Từ Hoàng Anh): regression tests from my Lab 7 usability test (docs/lab7/user_test-hoanganh.md).

Each test failed on the code before its fix (see docs/lab8/bugs-hoanganh.md, BUG-HA1..HA3).
"""

from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from assistant_core.config import Settings
from assistant_core.models import Message
from assistant_core.service import build_service
from assistant_core.splitter import split_questions

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
APP = str(ROOT / "ui" / "app.py")
ANSWER = {"role": "assistant", "content": "Answer", "request_id": "r1"}


@pytest.fixture
def real_service():
    return build_service(Settings(data_dir=DATA, kb_dir=DATA / "kb", llm_provider="stub"))


@pytest.fixture
def ui_client():
    """The UI with a fake backend client (the UI only talks to the API through AssistantClient)."""
    with patch("ui.api_client.AssistantClient") as factory:
        client = factory.return_value
        client.healthy.return_value = True
        client.send_feedback.return_value = True
        yield client


# ---- BUG-HA1 (obs 1) — mitigation 3 ------------------------------------------------------------


def test_two_questions_in_one_message_both_answered(real_service):
    """BUG-HA1: the thesis part of a two-question message was silently dropped (only S26#3 answered)."""
    r = real_service.handle(
        Message(text="Can I register my thesis with 118 credits, and where to replace a lost student card?")
    )
    ids = [s.id for s in r.sources]
    assert "H26#5.3" in ids and "S26#3" in ids  # thesis rule AND student-card rule
    assert "120" in r.answer and "I.102" in r.answer
    assert r.path != "abstain"


@pytest.mark.parametrize(
    "text",
    [
        "tuition for 18 credits and 2 retake",  # R11 control: "and" without a question word
        "Can I register my thesis and do an internship at the same time?",
        "Where is the library?",
    ],
)
def test_single_question_is_not_split(text):
    """Control: the mitigation must not cut a normal question in two."""
    assert split_questions(text) == [text]


def test_split_is_capped_at_three_questions():
    """A message with many questions never costs more than three answers (unrestricted resource use)."""
    text = "Where is the library? Where is room I.101? What is the retake fee? How do I get a student card?"
    assert len(split_questions(text)) == 3


# ---- BUG-HA2 (obs 2) ---------------------------------------------------------------------------


def test_feedback_buttons_have_text_and_confirmation_stays(ui_client):
    """BUG-HA2: bare 👍/👎 buttons vanished after a vote, leaving no lasting confirmation."""
    at = AppTest.from_file(APP)
    at.session_state.messages = [ANSWER]
    at.run()
    labels = {b.key: b.label for b in at.button}
    assert "Helpful" in labels["up0"] and "Not helpful" in labels["down0"]

    at.button(key="up0").click().run()
    at.run()  # a later rerun (e.g. the next question) must still show the confirmation
    assert any("Feedback recorded" in c.value for c in at.caption)


# ---- BUG-HA3 (obs 3) ---------------------------------------------------------------------------


def test_new_chat_button_resets_conversation(ui_client):
    """BUG-HA3: there was no way to start a new conversation without reloading the browser tab."""
    at = AppTest.from_file(APP).run()
    old_session = at.session_state.session_id
    at.session_state.messages = [*at.session_state.messages, {"role": "user", "content": "hi"}, ANSWER]
    at.session_state.rated = {"r1"}
    at.run()

    at.button(key="new_chat").click().run()

    assert len(at.session_state.messages) == 1  # only the welcome message
    assert at.session_state.messages[0]["role"] == "assistant"
    assert at.session_state.rated == set()
    assert at.session_state.session_id != old_session
