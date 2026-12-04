from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

from assistant_core.tools import parse_credits
from ui.api_client import AssistantClient, ChatResult


def test_chat_sends_the_same_trimmed_text_it_validates(monkeypatch):
    submitted = []

    def ask(self, message, session_id):
        submitted.append(message)
        return ChatResult(ok=True, answer="Received")

    monkeypatch.setattr(AssistantClient, "healthy", lambda self: True)
    monkeypatch.setattr(AssistantClient, "ask", ask)
    app_path = Path(__file__).resolve().parents[1] / "ui" / "app.py"
    app = AppTest.from_file(str(app_path)).run()
    app.chat_input[0].set_value("  Where is the library?  ").run()

    assert not app.exception
    assert submitted == ["Where is the library?"]


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(200, text="<html>Maintenance</html>"),
        httpx.Response(
            200, json={"answer": "Library", "intent": "office", "request_id": "a", "sources": [{"id": "S1"}]}
        ),
    ],
    ids=["maintenance-page", "missing-source-title"],
)
def test_invalid_chat_response_becomes_a_friendly_error(response):
    transport = httpx.MockTransport(lambda _: response)
    result = AssistantClient("http://api.test", transport=transport).ask("Where is the library?", "session-1")

    assert not result.ok
    assert "try again" in result.error


def test_superscript_in_pasted_fee_question_is_not_a_credit_count():
    assert parse_credits("tuition ² for 18 credits") == (18, 0)
