import json
from importlib.resources import files
from pathlib import Path

import pytest
import studio_prompts
from studio_prompts import PromptIntegrityError, load_prompt

ROOT = Path(str(files("studio_prompts")))


def test_every_prompt_file_is_locked_and_unchanged() -> None:
    lock = json.loads((ROOT / "prompts.lock.json").read_text())
    on_disk = {f"{p.parent.name}/{p.stem}" for p in (ROOT / "library").glob("*/v*.md")}
    assert on_disk == set(lock)
    for key in lock:
        name, version = key.split("/v")
        assert load_prompt(name, int(version)).ref == f"{name}@v{version}"


def test_edited_prompt_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "library/demo").mkdir(parents=True)
    (tmp_path / "library/demo/v1.md").write_text("edited")
    (tmp_path / "prompts.lock.json").write_text(json.dumps({"demo/v1": "0" * 64}))
    monkeypatch.setattr(studio_prompts, "files", lambda _: tmp_path)
    with pytest.raises(PromptIntegrityError):
        load_prompt("demo", 1)
