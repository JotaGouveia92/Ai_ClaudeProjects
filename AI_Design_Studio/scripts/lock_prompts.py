"""Add new prompt versions to prompts.lock.json. Refuses to re-lock an edited release."""

import json
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).parents[1] / "packages/prompts/src/studio_prompts"
LOCK = ROOT / "prompts.lock.json"

lock: dict[str, str] = json.loads(LOCK.read_text("utf-8")) if LOCK.exists() else {}
for path in sorted((ROOT / "library").glob("*/v*.md")):
    key = f"{path.parent.name}/{path.stem}"
    digest = sha256(path.read_bytes()).hexdigest()
    if lock.setdefault(key, digest) != digest:
        sys.exit(f"{key} was edited after release. Restore it and add a new version instead.")
LOCK.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", "utf-8")
print(f"{len(lock)} prompt(s) locked")
