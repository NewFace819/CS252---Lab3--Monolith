"""Lab 7 H1 (Đức Huy): the backend-down message must give a student a next step, not a developer command."""

import httpx

from ui.api_client import AssistantClient


def _down(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("connection refused", request=request)


def test_offline_message_gives_a_student_next_step():
    client = AssistantClient("http://test", transport=httpx.MockTransport(_down))
    r = client.ask("Can I register my thesis with 118 credits?", "s")
    assert not r.ok
    assert "try again" in r.error and "Training Office" in r.error
    assert "uvicorn" not in r.error and "Is the backend running?" not in r.error
