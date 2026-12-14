"""A tiny, intentionally-buggy app for CodeGuard to practice on.

Three planted issues, on purpose, so you can verify the agent finds
exactly these (no more, no less) before trusting it on anything real:

1. LINT issue    -> unused import `json` below (ruff will flag this).
2. SECURITY issue -> run_command() builds a shell command from raw user
   input and runs it with shell=True (bandit will flag this as B602/B604).
3. LOGIC bug      -> calculate_discount() has an off-by-one in the
   percentage math (divides by 100 twice), so it returns the wrong price.
   There is no test for it yet — that's also intentional (Phase 1/3 will
   have the agent write one).
"""

import json  # noqa placeholder for Phase 1: this import is never used
import os
import subprocess


def run_command(user_supplied_filename: str) -> str:
    """Lists a file's details. Planted security bug: shell injection."""
    command = "ls -la " + user_supplied_filename
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout


def calculate_discount(price: float, discount_percent: float) -> float:
    """Apply a percentage discount to a price.

    Planted logic bug: divides by 100 twice, so a 10% discount on $100
    returns $99.90 worth of *discount*, not a final price of $90.00.
    """
    discount_amount = price * (discount_percent / 100) / 100
    return price - discount_amount


if __name__ == "__main__":
    print(calculate_discount(100, 10))
