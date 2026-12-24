"""Applies to every Python test: none of them can reach the internet or use a real AI key.

A test that forgets to fake Claude fails here instead of spending money.
"""

import os
import socket
from collections.abc import Iterator
from ipaddress import ip_address
from typing import Any

import pytest

_CREDENTIALS = ("ANTHROPIC_", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")


class BlockedNetworkError(OSError):
    """A test tried to leave this computer."""


def _check(host: Any) -> None:
    name = host.decode() if isinstance(host, bytes) else host
    if name in (None, "", "localhost"):
        return
    try:
        local = ip_address(name).is_loopback
    except ValueError:
        local = False
    if not local:
        raise BlockedNetworkError(f"Tests cannot connect to {name}")


@pytest.fixture(autouse=True)
def no_paid_calls(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: Any) -> Iterator[None]:
    for name in list(os.environ):
        if name.upper().startswith(_CREDENTIALS):
            monkeypatch.delenv(name)
    # An `ant auth login` on this computer must not be found either.
    monkeypatch.setenv("ANTHROPIC_CONFIG_DIR", str(tmp_path_factory.getbasetemp() / "no-sign-in"))

    connect, connect_ex, lookup = (
        socket.socket.connect,
        socket.socket.connect_ex,
        socket.getaddrinfo,
    )

    def safe(original: Any) -> Any:
        def guarded(self: socket.socket, address: Any) -> Any:
            if self.family in (socket.AF_INET, socket.AF_INET6):
                _check(address[0])
            return original(self, address)

        return guarded

    def safe_lookup(host: Any, *args: Any, **kwargs: Any) -> Any:
        _check(host)
        return lookup(host, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", safe(connect))
    monkeypatch.setattr(socket.socket, "connect_ex", safe(connect_ex))
    monkeypatch.setattr(socket, "getaddrinfo", safe_lookup)
    yield
