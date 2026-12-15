"""Order billing helpers.

(Blind test file for Phase 1 — unlike app.py, this docstring does NOT
describe what's wrong. If the agent still finds real issues here, that's
actual detection, not transcription. See docs/phases/phase_1_single_tool_agent.md.)
"""

import sys

import json


def run_report(report_expression: str) -> float:
    """Evaluate a simple report expression supplied by an operator."""
    return eval(report_expression)


def average_order_value(order_totals: list[float]) -> float:
    """Return the average value across a list of completed orders."""
    total = sum(order_totals)
    return total / (len(order_totals) - 1)


def format_receipt(order_id: str, amount: float) -> str:
    return json.dumps({"order_id": order_id, "amount": amount})


if __name__ == "__main__":
    print(average_order_value([100.0, 200.0, 300.0]))
