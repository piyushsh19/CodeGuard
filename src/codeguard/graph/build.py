"""Wires scan -> triage -> generate_fix -> verify -> report into an actual
LangGraph StateGraph, including the conditional retry edge.

Run it directly:

    python -m codeguard.graph.build
"""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph
from rich import print as rprint
from rich.panel import Panel

from codeguard.graph.nodes import (
    MAX_ATTEMPTS,
    generate_fix_node,
    report_node,
    scan_node,
    triage_node,
    verify_node,
)
from codeguard.graph.state import CodeGuardState


def route_after_verify(state: CodeGuardState) -> str:
    """The one conditional edge in this graph.

    This is the whole reason Phase 2 uses a graph instead of a linear
    chain: a chain can't express "try again, but only twice, then give up
    and tell a human" - a graph can.
    """
    verification = state.get("verification_result") or {}
    if verification.get("passed"):
        return "report"
    if state.get("attempt_count", 0) < MAX_ATTEMPTS:
        return "generate_fix"
    return "report"  # attempts exhausted -> report still runs, but verdict will say "needs human"


def build_graph():
    graph = StateGraph(CodeGuardState)

    graph.add_node("scan", scan_node)
    graph.add_node("triage", triage_node)
    graph.add_node("generate_fix", generate_fix_node)
    graph.add_node("verify", verify_node)
    graph.add_node("report", report_node)

    graph.add_edge(START, "scan")
    graph.add_edge("scan", "triage")
    graph.add_edge("triage", "generate_fix")
    graph.add_edge("generate_fix", "verify")
    graph.add_conditional_edges(
        "verify",
        route_after_verify,
        {"generate_fix": "generate_fix", "report": "report"},
    )
    graph.add_edge("report", END)

    return graph.compile()


if __name__ == "__main__":
    compiled = build_graph()

    rprint(Panel(compiled.get_graph().draw_mermaid(), title="Graph structure (Mermaid)", style="bold blue"))

    final_state = compiled.invoke({"repo_path": "sandbox_repo"})

    rprint(
        Panel(
            "\n".join(final_state.get("report_sections", [])),
            title="FINAL REPORT",
            style="bold magenta",
        )
    )
