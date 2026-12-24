"""Proves the block in conftest.py works, so a test can never reach a paid service."""

import os
import socket

import pytest


def test_an_address_outside_this_computer_is_refused() -> None:
    with socket.socket() as sock, pytest.raises(OSError, match="Tests cannot connect"):
        sock.connect(("192.0.2.1", 443))


def test_a_name_is_not_looked_up() -> None:
    with pytest.raises(OSError, match="Tests cannot connect"):
        socket.getaddrinfo("api.anthropic.com", 443)


def test_no_key_is_visible() -> None:
    assert not [name for name in os.environ if name.startswith("ANTHROPIC_API")]
