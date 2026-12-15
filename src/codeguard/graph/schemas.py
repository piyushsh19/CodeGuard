"""Structured-output schemas for the LLM-backed graph nodes.

Phase 1 taught us that free-text output can't be reliably sorted into
"definite bug" vs. "style opinion" by downstream code, and that a 7B
model can't be trusted to hand-retype a whole file correctly. Both
lessons point the same direction: force the model into a schema,
don't parse prose.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class TriagedFinding(BaseModel):
    """One finding, after the model has categorized and scored it."""

    file: str
    line: int
    category: Literal["style", "security", "logic"] = Field(
        description="style = lint/formatting, security = real security risk, "
        "logic = a genuine behavioral bug"
    )
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="How confident the model is this is a real, worth-fixing issue "
        "(not how severe it is - severity is the category, confidence is certainty).",
    )
    message: str = Field(description="One-line description of the issue")
    rationale: str = Field(description="Why this is a real issue, one or two sentences")


class TriageResult(BaseModel):
    """Output of the triage node: the raw findings, sorted and scored."""

    findings: list[TriagedFinding]


class FixProposal(BaseModel):
    """Output of the generate_fix node for a single finding."""

    explanation: str = Field(description="What's being changed and why, one or two sentences")
    fixed_code: str = Field(description="The complete corrected version of the function/snippet "
                             "that was broken - not the whole file")
    test_code: str = Field(description="A pytest test function that would fail against the "
                            "original buggy code and pass against fixed_code")
