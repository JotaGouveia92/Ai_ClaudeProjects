"""Versioned prompts.

A released prompt file never changes: edits are new versions (`v2.md`). `prompts.lock.json`
holds the hash of every released file, and a mismatch stops the process at load time, so each
stored artifact can be traced to the exact text that produced it.
"""

import json
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from importlib.resources import files


class PromptIntegrityError(RuntimeError):
    """A prompt is missing from the lock file or differs from its released text."""


@dataclass(frozen=True, slots=True)
class Prompt:
    name: str
    version: int
    text: str
    digest: str

    @property
    def ref(self) -> str:
        return f"{self.name}@v{self.version}"


@cache
def load_prompt(name: str, version: int) -> Prompt:
    root = files("studio_prompts")
    key = f"{name}/v{version}"
    lock: dict[str, str] = json.loads((root / "prompts.lock.json").read_text("utf-8"))
    text = (root / "library" / name / f"v{version}.md").read_text("utf-8")
    digest = sha256(text.encode()).hexdigest()
    if lock.get(key) != digest:
        raise PromptIntegrityError(f"{key} does not match prompts.lock.json")
    return Prompt(name=name, version=version, text=text, digest=digest)
