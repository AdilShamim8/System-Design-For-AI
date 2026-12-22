"""Write a measured artifact to docs/audit/artifacts/ with the git SHA.

Shared convention (mirrors the existing flagship modules): every
labs/code module's run() lands its measured results as JSON beside the
run, tagged with the repo HEAD so the number is traceable to the commit
that produced it. Import-light on purpose: only stdlib, and missing git
records null instead of failing the run.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def git_sha() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=10, check=True,
        ).stdout.strip()
    except (subprocess.SubprocessError, OSError):
        return None


def write_artifact(module: str, payload: dict) -> str | None:
    artifacts = Path("docs/audit/artifacts")
    artifacts.mkdir(parents=True, exist_ok=True)
    doc = {"module": module, "git_sha": git_sha(), **payload}
    path = artifacts / f"{module.rsplit('.', 1)[-1]}.json"
    path.write_text(json.dumps(doc, indent=1))
    return str(path)
