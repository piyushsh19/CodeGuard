"""The shared state object that flows through every node in the graph.

This is the exact `CodeGuardState` designed in docs/01_architecture.md -
code and docs are meant to stay in sync; if you change one, change the other.
"""

from __future__ import annotations

from typing import Optional, TypedDict


class CodeGuardState(TypedDict, total=False):
    repo_path: str
    raw_findings: list[dict]
    triaged_findings: list[dict]
    current_finding: Optional[dict]
    candidate_patch: Optional[str]
    candidate_test: Optional[str]
    verification_result: Optional[dict]
    report_sections: list[str]
    attempt_count: int
