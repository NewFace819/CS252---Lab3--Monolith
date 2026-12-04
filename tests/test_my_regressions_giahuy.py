"""Part E: newly reproduced client bugs, not invented Lab 7 participant feedback."""

import httpx

from ui.api_client import AssistantClient


def test_non_json_success_response_returns_retryable_error():
    client = AssistantClient(
        "http://api.test",
        transport=httpx.MockTransport(
            lambda req: httpx.Response(200, text="temporarily unavailable", headers={"Content-Type": "text/html"})
        ),
    )
    result = client.ask("hi", "test-session")
    assert not result.ok and "try again" in result.error.lower()


def test_missing_request_id_does_not_crash_chat():
    client = AssistantClient(
        "http://api.test",
        transport=httpx.MockTransport(lambda req: httpx.Response(200, json={"answer": "Hello", "intent": "greeting"})),
    )
    result = client.ask("hi", "test-session")
    assert not result.ok and "try again" in result.error.lower()


def test_invalid_source_entries_are_rejected_before_ui_formatting():
    client = AssistantClient(
        "http://api.test",
        transport=httpx.MockTransport(
            lambda req: httpx.Response(
                200, json={"answer": "Policy", "intent": "rule", "request_id": "test-request", "sources": [None]}
            )
        ),
    )
    result = client.ask("thesis registration", "test-session")
    assert not result.ok and "try again" in result.error.lower()
