import logging

import pytest

from assistant_core.config import Settings, load_settings
from assistant_core.errors import ConfigError
from assistant_core.logging_setup import JsonFormatter
from assistant_core.tools import parse_credits, tuition


def test_retake_number_as_word():
    credits, retakes = parse_credits("tuition for 18 credits and two retakes")

    assert (credits, retakes) == (18, 2)
    assert tuition(credits, retakes, 450_000, 1.5, 30) == 9_450_000


def test_word_count_belongs_to_credits_or_retakes():
    assert parse_credits("tuition for one student taking 18 credits and ten retakes") == (18, 10)
    assert parse_credits("tuition for six credits and 2 retakes") == (6, 2)


def test_config_and_log_output_keep_secrets_private(monkeypatch):
    secrets = {
        "LLM_API_KEY": "example-llm-test-value",
        "API_ADMIN_KEY": "example-admin-test-value",
        "SESSION_SALT": "example-salt-test-value",
    }
    for env, value in secrets.items():
        monkeypatch.setenv(env, value)
        assert Settings.model_fields[env.lower()].repr is False

    settings = load_settings(env_file=None)
    record = logging.LogRecord("assistant_core", logging.INFO, __file__, 1, "Settings: %r", (settings,), None)
    rendered = JsonFormatter().format(record)
    monkeypatch.setenv("MAX_CREDITS", secrets["API_ADMIN_KEY"])

    with pytest.raises(ConfigError) as error:
        load_settings(env_file=None)

    for value in secrets.values():
        assert value not in rendered
        assert value not in str(error.value)
