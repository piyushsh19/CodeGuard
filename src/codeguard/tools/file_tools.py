"""Phase 1's one and only tool: read a file.

This is deliberately the smallest possible tool, so the loop in
agent/phase1_loop.py stays easy to read end to end. Real scanning tools
(ruff/bandit/pytest/git) are added in Phase 3.
"""

from __future__ import annotations

from pathlib import Path

from langchain_core.tools import tool


@tool
def read_file(path: str) -> str:
    """Read and return the full text contents of a file at the given path.

    Use this whenever you need to see what's actually in a file before
    commenting on it — never guess a file's contents from its name alone.
    """
    file_path = Path(path)
    if not file_path.exists():
        # Returned as a normal string, not raised: the model needs to see
        # the error as a tool result and react to it (that's the point of
        # the "break it on purpose" step in Phase 1) rather than the whole
        # process crashing.
        return f"ERROR: no such file: {path}"
    if not file_path.is_file():
        return f"ERROR: not a file: {path}"
    try:
        return file_path.read_text(encoding="utf-8")
    except Exception as exc:  # noqa: BLE001 - surface any read error to the model
        return f"ERROR: could not read {path}: {exc}"
