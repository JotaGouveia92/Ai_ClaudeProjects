import json
import logging

import pytest
from studio_observability import configure_observability, get_logger, redact


def test_redacts_by_key_and_by_value() -> None:
    clean = redact(
        {
            "Authorization": "Bearer x",
            "note": "key sk-ant-api03-abc_DEF at postgresql://user:hunter2@db/x",
            "nested": [{"api_key": "x", "run_id": "42"}],
            "brief": {"business_name": "Client"},
        }
    )
    dumped = json.dumps(clean)
    for secret in ("Bearer", "sk-ant", "hunter2", "Client"):
        assert secret not in dumped
    assert "42" in dumped


def test_log_pipeline_redacts_structured_library_and_exception_logs(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_observability("test", environment="test")
    get_logger("a").info("event", password="hunter2")
    logging.getLogger("lib").warning("using %s", "sk-ant-api03-leak")
    try:
        raise ValueError("bad key sb_secret_leak")
    except ValueError:
        get_logger("a").exception("failed")
    out = capsys.readouterr().out
    lines = [json.loads(line) for line in out.splitlines()]
    assert len(lines) == 3
    for secret in ("hunter2", "sk-ant-api03", "sb_secret_leak"):
        assert secret not in out
