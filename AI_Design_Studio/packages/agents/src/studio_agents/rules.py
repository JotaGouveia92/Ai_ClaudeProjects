"""Checks that more than one agent needs."""

import re
from collections.abc import Iterable

PLACEHOLDER_PROBLEM = "Replace placeholder text and markup with real content."

_PLACEHOLDER = re.compile(r"lorem ipsum|\bTBD\b|\bTODO\b|\[[^\]]*\]|<[^>]+>", re.IGNORECASE)
_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def has_placeholder(texts: Iterable[str]) -> bool:
    return any(_PLACEHOLDER.search(text) for text in texts)


def numbers(*texts: str) -> set[str]:
    """Every number written in digits. `1,5` and `1.5` count as the same one."""
    return {match.replace(",", ".") for text in texts for match in _NUMBER.findall(text)}


def same_words(text: str) -> str:
    """The text with its line breaks and repeated spaces evened out, for comparing quotes."""
    return " ".join(text.split())
