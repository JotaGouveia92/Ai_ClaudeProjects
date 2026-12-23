"""Keep credentials and client content out of logs, whatever a caller passes in."""

import re
from collections.abc import Mapping, MutableMapping
from typing import Any

REDACTED = "[redacted]"
_SENSITIVE_KEYS = re.compile(
    r"(authorization|cookie|password|passwd|secret|api_?key|access_?token|refresh_?token|jwt"
    r"|dsn|database_url|^brief$|^content$|^prompt$|^comment$)",
    re.IGNORECASE,
)
_SENSITIVE_VALUES = re.compile(
    r"sk-ant-[\w-]+|sb_secret_[\w-]+|eyJ[\w-]+\.[\w-]+\.[\w-]+|(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"
)


def redact(value: Any) -> Any:
    if isinstance(value, str):
        return _SENSITIVE_VALUES.sub(REDACTED, value)
    if isinstance(value, Mapping):
        return {
            k: REDACTED if _SENSITIVE_KEYS.search(str(k)) else redact(v) for k, v in value.items()
        }
    if isinstance(value, list | tuple | set):
        return [redact(v) for v in value]
    return value


def redact_event(
    _logger: Any, _method: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    clean: MutableMapping[str, Any] = redact(event_dict)
    return clean
