import json
import logging

from assistant_core.logging_setup import JsonFormatter


def record_with_message(message):
    return logging.LogRecord("assistant_core", logging.INFO, __file__, 1, message, (), None)


def test_empty_log_message_remains_empty():
    assert json.loads(JsonFormatter().format(record_with_message("")))["msg"] == ""


def test_zero_latency_is_preserved():
    record = record_with_message("handled")
    record.latency_ms = 0
    assert json.loads(JsonFormatter().format(record))["latency_ms"] == 0


def test_large_latency_is_preserved():
    record = record_with_message("handled")
    record.latency_ms = 1e300
    assert json.loads(JsonFormatter().format(record))["latency_ms"] == 1e300


def test_vietnamese_log_message_stays_readable():
    message = "Đã xử lý học phí"
    line = JsonFormatter().format(record_with_message(message))
    assert message in line
    assert json.loads(line)["msg"] == message


def test_wrong_type_in_latency_does_not_break_the_log():
    record = record_with_message("handled")
    record.latency_ms = object()
    line = json.loads(JsonFormatter().format(record))
    assert line["msg"] == "handled"
    assert "latency_ms" not in line
