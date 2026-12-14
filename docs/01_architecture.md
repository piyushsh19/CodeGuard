# 01 — Architecture

## High-level flow

```
                ┌──────────────────────┐
                │   Target repo path    │
                └──────────┬───────────┘
                           │
                 ┌─────────▼──────────┐
                 │   1. Scan tools     │  ruff, bandit (Phase 3)
                 │  (deterministic)    │
                 └─────────┬──────────┘
                           │ raw findings (JSON)
                 ┌─────────▼──────────┐
                 │  2. Triage node     │  LLM groups/ranks findings
                 │   (LangGraph node)  │  by severity + confidence
                 └─────────┬──────────┘
                           │ triaged findings
              ┌────────────▼─────────────┐
              │ 3. For each high-conf    │  loop/branch in the graph
              │    finding: Fix + Test   │  (Phase 2/3)
              │    generation node       │
              └────────────┬─────────────┘
                           │ candidate patch + test
                 ┌─────────▼──────────┐
                 │ 4. Sandbox apply +  │  new git branch, run full
                 │    verify node      │  test suite (Phase 3/5)
                 └─────────┬──────────┘
                           │ pass/fail result
                 ┌─────────▼──────────┐
                 │ 5. Report node      │  Markdown report +
                 │                     │  human approval gate
                 └─────────┬──────────┘
                           │
                 ┌─────────▼──────────┐
                 │  Human reviews &    │  (never automated)
                 │  merges manually    │
                 └─────────────────────┘
```

## Why a graph, not a single prompt-loop

A naive agent is "give the LLM tools in a while-loop and hope." That works for simple tasks but breaks down once you need:
- Deterministic steps that must always run (running the linter isn't a judgment call).
- Branching (different handling for a security finding vs. a style nit).
- Retries with bounded attempts (don't let the agent loop forever trying to fix the same thing).
- A clear audit trail of *which step produced which output* (needed for trust + evaluation).

LangGraph models the agent as an explicit state machine: nodes are functions (some deterministic, some LLM calls), edges decide what runs next, and a shared `State` object flows through. This is the dominant pattern in production agent systems today (it's also roughly how more mature frameworks like AutoGPT-successors and most "agentic workflow" tools work under the hood).

## State object (grows through the phases)

```python
class CodeGuardState(TypedDict):
    repo_path: str
    raw_findings: list[dict]        # from Phase 3 scanners
    triaged_findings: list[dict]    # from Phase 2 triage node
    current_finding: dict | None
    candidate_patch: str | None
    candidate_test: str | None
    verification_result: dict | None
    report_sections: list[str]
    attempt_count: int              # guardrail: cap retries (Phase 5)
```

## Tool boundary (what the agent is allowed to touch)

This is decided up front because it's a safety-critical design choice, not an afterthought:

- **Read**: any file under `repo_path`.
- **Write**: only inside a dedicated git branch created by CodeGuard, never `main`.
- **Execute**: `ruff`, `bandit`, `pytest`, `git` — allow-listed commands only, run inside the sandbox repo, with a timeout.
- **Network**: none, by default. The agent should never need internet access to fix code in a repo it can already read.

This allow-list lives in `src/codeguard/tools/` and is enforced in code, not just "the prompt tells it not to."

## Models

- Primary reasoning/triage/fix-writing: Claude (Anthropic API) — strong at code + structured reasoning.
- Everything is provider-agnostic via LangChain's model wrappers, so swapping models later is a one-line change.

## Decision log additions go here as we build

(We'll append entries here as real choices come up — e.g. "why we capped retries at 2," "why triage runs as one LLM call instead of one-per-finding.")

| Date | Decision | Reason |
|---|---|---|
| Phase 0 | Lowered `requires-python` from `>=3.11` to `>=3.10` | Dev machine only has system Python 3.10.12 (no Homebrew/pyenv Python installed). LangGraph, LangChain, and the Anthropic SDK all fully support 3.10, so there's no real cost — installing a newer Python first would've been a pure detour. |
| Phase 0 | Switched primary model from Anthropic Claude (hosted API) to local Ollama running `qwen2.5:7b`, embeddings via `nomic-embed-text` | No Anthropic key set up yet; the user already has Ollama running locally with both models pulled. Free and fully private, and matches the "provider-agnostic via LangChain wrappers" design goal from day one — can swap back to Claude later by changing `MODEL_PROVIDER` in `.env`, no code restructuring needed. Tradeoff accepted knowingly: a local 7B model is materially less reliable at code reasoning than Claude, especially for structured-output steps (Phase 2's triage node) and multi-file reasoning (Phase 4) — expect to revisit this once correctness, not cost, becomes the bottleneck. |
| Phase 0 | Agent code runs in the user's native macOS terminal, not the bridged Linux dev-VM shell | The dev-VM used for file/shell operations in this session cannot reach `localhost:11434` on the user's Mac (network-isolated sandbox) and its `.venv` is Linux-only, incompatible with macOS. Any step that calls Ollama must run on the Mac itself. |
