import json

import structlog

from noura.log_config import allowlist_processor, configure_logging

# Test 1: the filter function on its own. No structlog setup needed.


def test_keeps_allowed_fields():
    fields = {"event": "doc_loaded", "doc_id": "abc"}

    result = allowlist_processor(None, "info", fields)

    assert result == {"event": "doc_loaded", "doc_id": "abc"}


def test_drops_forbidden_fields():
    fields = {"event": "chat", "doc_id": "abc", "user_message": "I feel dizzy"}

    result = allowlist_processor(None, "info", fields)

    assert "user_message" not in result  # the forbidden field is gone
    assert result["doc_id"] == "abc"  # the allowed field is still there


def test_empty_input():
    assert allowlist_processor(None, "info", {}) == {}


# Test 2: the whole logging setup, from log call to printed line.


def test_printed_log_has_no_forbidden_fields(capsys):
    configure_logging()  # set up logging the way the app will
    log = structlog.get_logger()

    log.info("doc_loaded", doc_id="abc", user_message="I'm bleeding heavily")

    printed = capsys.readouterr().out  # capsys captured what was printed
    line = json.loads(printed)  # turn the JSON text into a dictionary

    assert line["event"] == "doc_loaded"
    assert line["level"] == "info"
    assert line["doc_id"] == "abc"
    assert "user_message" not in line
    assert "bleeding" not in printed  # the text appears nowhere in the output
