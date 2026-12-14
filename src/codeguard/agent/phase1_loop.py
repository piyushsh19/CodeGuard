"""Phase 1 — the smallest real agent loop: one tool, one task, no graph.

Run it directly:

    python -m codeguard.agent.phase1_loop sandbox_repo/app.py

This is the raw think -> act -> observe loop with every intermediate step
printed, so you see exactly what a framework like LangGraph is abstracting
away once we move to Phase 2. Nothing here is hidden on purpose.
"""

from __future__ import annotations

import sys

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from rich import print as rprint
from rich.panel import Panel

from codeguard.config import get_chat_model
from codeguard.tools.file_tools import read_file

MAX_STEPS = 6  # guardrail: never let the loop run forever if something misbehaves

SYSTEM_PROMPT = """You are a careful code reviewer.

You have exactly one tool available: read_file(path).

When given a file path, you must:
1. Call read_file to see the actual contents - never guess what's in a \
file from its name or path alone.
2. Carefully look for real issues: unused imports, security problems \
(especially shell/subprocess/eval misuse), and logic bugs.
3. Give a clear, numbered list of the issues you find, each with the line \
or function it's in and a one-sentence explanation of why it's a problem.

If the tool returns an error (the file doesn't exist, etc.), explain that \
clearly to the user instead of making up file contents."""


TOOLS_BY_NAME = {"read_file": read_file}


def run_phase1_review(path: str) -> str:
    """Run the single-tool review loop against one file and return the
    model's final answer (also prints every intermediate step as it goes)."""
    model = get_chat_model().bind_tools([read_file])

    messages: list = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Please review this file: {path}"),
    ]

    for step in range(1, MAX_STEPS + 1):
        rprint(Panel(f"Step {step}: asking the model...", style="cyan"))
        response: AIMessage = model.invoke(messages)
        messages.append(response)

        if response.content:
            rprint(Panel(str(response.content), title="Model said", style="white"))

        tool_calls = response.tool_calls or []
        if not tool_calls:
            # No more tool calls requested -> the model is giving its final answer.
            return str(response.content)

        for call in tool_calls:
            name = call["name"]
            args = call["args"]
            rprint(
                Panel(
                    f"Tool call requested: {name}({args})",
                    title="Action",
                    style="yellow",
                )
            )

            tool_fn = TOOLS_BY_NAME.get(name)
            if tool_fn is None:
                result = f"ERROR: unknown tool requested: {name}"
            else:
                result = tool_fn.invoke(args)

            rprint(Panel(str(result)[:2000], title="Observation", style="green"))

            messages.append(
                ToolMessage(content=str(result), tool_call_id=call["id"])
            )

    return (
        "Stopped after reaching MAX_STEPS without a final answer - this is the "
        "guardrail in action, not a crash. Investigate why the model kept "
        "calling tools instead of concluding."
    )


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "sandbox_repo/app.py"
    final_answer = run_phase1_review(target)
    rprint(Panel(final_answer, title="FINAL ANSWER", style="bold magenta"))
