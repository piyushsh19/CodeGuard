"""Phase 2 graph nodes.

scan_node and verify_node are STUBS this phase (real versions land in
Phase 3 with ruff/bandit/pytest). triage_node and generate_fix_node are
REAL LLM calls using structured output, which is the actual new concept
this phase teaches.

Every node has the same shape on purpose: `(state: CodeGuardState) ->
dict`, returning only the keys it changes. LangGraph merges that partial
dict into the running state - this is what makes nodes composable and
independently testable.
"""

from __future__ import annotations

from rich import print as rprint
from rich.panel import Panel

from codeguard.config import get_chat_model
from codeguard.graph.schemas import FixProposal, TriageResult
from codeguard.graph.state import CodeGuardState
from codeguard.tools.file_tools import read_file

MAX_ATTEMPTS = 2  # guardrail: never retry the same finding forever (Phase 5 hardens this)


def scan_node(state: CodeGuardState) -> dict:
    """STUB: hardcoded findings instead of a real ruff/bandit run.

    Deliberately points at a real file with a real bug (billing.py's
    off-by-one) so Phase 3 can swap this stub for the real scanner without
    changing anything downstream - the shape of raw_findings is what matters,
    not whether a human or a tool produced it.
    """
    rprint(Panel("scan_node: using stubbed findings (real scanner lands in Phase 3)", style="dim"))
    raw_findings = [
        {
            "file": "sandbox_repo/billing.py",
            "line": 14,
            "tool": "stub",
            "message": "average_order_value divides by (len(order_totals) - 1)",
        },
        {
            "file": "sandbox_repo/billing.py",
            "line": 10,
            "tool": "stub",
            "message": "run_report calls eval() on externally supplied input",
        },
    ]
    return {"raw_findings": raw_findings, "attempt_count": 0, "report_sections": []}


def triage_node(state: CodeGuardState) -> dict:
    """REAL LLM call: categorize + score each raw finding with structured output."""
    model = get_chat_model().with_structured_output(TriageResult)

    findings_text = "\n".join(
        f"- {f['file']}:{f['line']} ({f['tool']}): {f['message']}"
        for f in state["raw_findings"]
    )
    prompt = (
        "You are triaging static-analysis findings for a code-review agent.\n"
        "For each finding below, decide:\n"
        "- category: style (lint/formatting), security (real security risk), "
        "or logic (a genuine behavioral bug)\n"
        "- confidence: 0.0-1.0, how sure you are this is a real issue worth fixing\n\n"
        f"Findings:\n{findings_text}"
    )

    rprint(Panel("triage_node: asking the model to categorize + score findings", style="cyan"))
    result: TriageResult = model.invoke(prompt)

    triaged = [f.model_dump() for f in result.findings]
    rprint(Panel(str(triaged), title="triage_node output", style="green"))

    # Phase 2 keeps this simple: work one finding at a time, highest-confidence first.
    # Looping over *all* findings is Phase 3's job, once there's a real verify step
    # to make a loop meaningful.
    triaged_sorted = sorted(triaged, key=lambda f: f["confidence"], reverse=True)
    current = triaged_sorted[0] if triaged_sorted else None

    return {"triaged_findings": triaged_sorted, "current_finding": current}


def generate_fix_node(state: CodeGuardState) -> dict:
    """REAL LLM call: propose a fix + test for the current finding."""
    finding = state.get("current_finding")
    if finding is None:
        # Guards against a scan/triage run that found nothing - not reachable with
        # today's stub data, but will be the very first real edge case once Phase 3
        # points scan_node at a repo with no findings at all.
        rprint(Panel("generate_fix_node: no current_finding - nothing to fix, skipping", style="dim"))
        return {"candidate_patch": None, "candidate_test": None}

    file_content = read_file.invoke({"path": finding["file"]})

    model = get_chat_model().with_structured_output(FixProposal)
    prompt = (
        "You are fixing one specific finding in a Python file.\n\n"
        f"Finding: {finding['message']} (category: {finding['category']}, "
        f"file: {finding['file']}, line: {finding['line']})\n\n"
        f"Full file contents:\n```python\n{file_content}\n```\n\n"
        "Propose a fix for ONLY the affected function, plus a pytest test "
        "that fails against the original buggy behavior and passes against "
        "your fix."
    )

    rprint(Panel(f"generate_fix_node: proposing a fix for: {finding['message']}", style="cyan"))
    result: FixProposal = model.invoke(prompt)
    rprint(Panel(result.explanation, title="generate_fix_node proposal", style="green"))

    return {"candidate_patch": result.fixed_code, "candidate_test": result.test_code}


def verify_node(state: CodeGuardState) -> dict:
    """STUB: real pytest execution lands in Phase 3.

    Deliberately fails on the first attempt and passes on the retry, so the
    conditional retry edge actually gets exercised in this phase instead of
    being dead code we merely intend to test later (see docs/phases/
    phase_2_langgraph_planning.md for why this differs from the original
    "always pass" stub plan).
    """
    attempt = state.get("attempt_count", 0)
    passed = attempt >= 1
    rprint(
        Panel(
            f"verify_node (stub): attempt {attempt} -> {'PASS' if passed else 'FAIL (will retry)'}",
            style="yellow",
        )
    )
    return {
        "verification_result": {"passed": passed, "detail": "stubbed - real pytest in Phase 3"},
        "attempt_count": attempt + 1,
    }


def report_node(state: CodeGuardState) -> dict:
    """Assemble the final Markdown report from everything gathered so far."""
    finding = state.get("current_finding") or {}
    verification = state.get("verification_result") or {}
    passed = verification.get("passed", False)

    verdict = "READY TO MERGE (after human review)" if passed else "NEEDS HUMAN - could not verify a fix"

    section = (
        f"## Finding: {finding.get('message', 'n/a')}\n\n"
        f"- File: {finding.get('file', 'n/a')}:{finding.get('line', 'n/a')}\n"
        f"- Category: {finding.get('category', 'n/a')} "
        f"(confidence: {finding.get('confidence', 'n/a')})\n"
        f"- Attempts used: {state.get('attempt_count', 0)}\n"
        f"- Verdict: **{verdict}**\n\n"
        f"### Proposed fix\n```python\n{state.get('candidate_patch', '(none)')}\n```\n\n"
        f"### Proposed test\n```python\n{state.get('candidate_test', '(none)')}\n```\n"
    )

    sections = state.get("report_sections", []) + [section]
    rprint(Panel("report_node: assembling final report", style="magenta"))
    return {"report_sections": sections}
