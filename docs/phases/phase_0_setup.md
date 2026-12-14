# Phase 0 — Environment Setup

**Goal:** a working Python environment, API keys configured, repo scaffolded, and a tiny "sandbox repo" seeded with real bugs for the agent to work on later.

**Concept taught:** nothing agentic yet — but getting this right (isolated env, pinned deps, secrets out of git) is exactly what separates a toy script from something you'd trust in production.

## Steps

1. **Python environment**
   - Confirm Python ≥ 3.10: `python3 --version` (your machine has 3.10.12, no 3.11+ available without installing one — 3.10 is fine for everything in this project, see decision log in `docs/01_architecture.md`)
   - Create a virtual env inside the project: `python3 -m venv .venv && source .venv/bin/activate`

2. **Install dependencies**
   - `pip install -r requirements.txt`
   - Core packages: `langgraph`, `langchain`, `langchain-anthropic`, `anthropic`, `ruff`, `bandit`, `pytest`, `python-dotenv`, `rich` (nice CLI output), `langsmith` (optional, Phase 6).

3. **API keys**
   - Copy `.env.example` → `.env`.
   - Fill in `ANTHROPIC_API_KEY` (and `LANGCHAIN_API_KEY` later, for Phase 6 tracing).
   - Confirm `.env` is in `.gitignore` (it already is — check before your first commit).

4. **Git init**
   - `git init` at the project root.
   - First commit: scaffold + docs only, no secrets.

5. **Seed the sandbox repo**
   - `sandbox_repo/` will hold a tiny fake project (a few Python files) with intentionally planted issues:
     - a lint issue (unused import, bad naming)
     - a security issue (e.g. `eval()` on user input, a hardcoded secret, `subprocess` with `shell=True`)
     - a real logic bug with a failing/missing test
   - We'll write this together in Phase 1 so you see exactly what the agent is being asked to fix — don't let me hand you a mystery repo.

6. **Sanity check**
   - Run `python -c "import langgraph, langchain_anthropic; print('ok')"` — should print `ok`.
   - Run `ruff --version` and `bandit --version` — both should respond.

## Done when

- [ ] `.venv` active, all imports succeed
- [ ] `.env` has a real Anthropic key, is git-ignored
- [ ] First commit made
- [ ] You can explain in one sentence why we don't let the agent touch `main` directly (see `docs/01_architecture.md`)

## Up next

`phase_1_single_tool_agent.md` — build the smallest possible agent loop: one tool, one task, no graph yet. This is where we actually start teaching the core agent-loop concept.
