"""Lab 8 H1 (Từ Hoàng Anh): prove or replace one AI-generated function.

Function: P4 `add` (POST /add) in lab04/practice/hoanganh/hello_api.py, written with Antigravity AI in Lab 4
(see docs/ai-use-log.md, 2026-11-06). Its own test only checked 2 + 3 and a missing field.

Result before the fix: 3 of these tests FAILED — 1e308 + 1e308 and NaN came back as 200 {"sum": null},
and `true` / "2" were accepted as numbers. Fixed in hello_api.py (strict, finite floats; overflow → 422).
"""

import importlib.util
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

HELLO_API = Path(__file__).resolve().parents[1] / "lab04" / "practice" / "hoanganh" / "hello_api.py"


def _load_app():
    spec = importlib.util.spec_from_file_location("hello_api_hoanganh", HELLO_API)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app


@pytest.fixture(scope="module")
def client():
    return TestClient(_load_app(), raise_server_exceptions=False)


def test_add_happy_path(client):
    assert client.post("/add", json={"a": 2, "b": 3.5}).json() == {"sum": 999.0}


@pytest.mark.parametrize("body", [{}, {"a": 2}, {"b": 3}])
def test_add_empty_or_missing_field_is_422(client, body):
    assert client.post("/add", json=body).status_code == 422


def test_add_no_body_is_422(client):
    assert client.post("/add").status_code == 422


def test_add_zero(client):
    assert client.post("/add", json={"a": 0, "b": 0}).json() == {"sum": 0.0}
    assert client.post("/add", json={"a": -0.0, "b": 0}).status_code == 200


def test_add_negative_and_small(client):
    assert client.post("/add", json={"a": -2.5, "b": 1}).json() == {"sum": -1.5}


def test_add_very_large_values_still_exact_when_finite(client):
    assert client.post("/add", json={"a": 10**15, "b": 10**15}).json() == {"sum": 2e15}


def test_add_overflow_is_rejected_not_null(client):
    """FAILED before the fix: 1e308 + 1e308 = inf, which was sent back as 200 {"sum": null}."""
    r = client.post("/add", json={"a": 1e308, "b": 1e308})
    assert r.status_code == 422
    assert "too large" in r.json()["detail"]


def test_add_nan_is_rejected(client):
    """FAILED before the fix: Python's JSON parser accepts NaN, and the answer was {"sum": null}."""
    r = client.post("/add", content=b'{"a": NaN, "b": 1}', headers={"Content-Type": "application/json"})
    assert r.status_code == 422


@pytest.mark.parametrize("value", ["hai", "hai mươi", "２", "một trăm"])
def test_add_vietnamese_text_is_422(client, value):
    assert client.post("/add", json={"a": value, "b": 1}).status_code == 422


@pytest.mark.parametrize("value", [True, "2", None, [1], {"x": 1}])
def test_add_wrong_types_are_422(client, value):
    """FAILED before the fix for True (→ 1.0) and "2" (→ 2.0): lax parsing turned them into numbers."""
    assert client.post("/add", json={"a": value, "b": 1}).status_code == 422


def test_add_body_must_be_an_object(client):
    assert client.post("/add", json=[1, 2]).status_code == 422
