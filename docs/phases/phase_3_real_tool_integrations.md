# Phase 3 — Real Tool Integrations

**Goal:** replace every stub from Phase 2 with real, working tools: `ruff` + `bandit` for scanning, `git` for branching/patching, `pytest` for verification.

**Real-world problem slice:** this is the phase where CodeGuard stops being a demo and starts producing a real diff you could actually review and merge.

**Concept taught:** wrapping real CLI tools as agent tools safely (subprocess handling, timeouts, parsing real-world messy output), and the "deterministic tools + probabilistic LLM" split that defines production coding agents.

## Steps

1. **`scan` tools** (`src/codeguard/tools/scan.py`)
   - `run_ruff(repo_path) -> list[dict]` — run `ruff check --output-format=json`, parse into your finding schema.
   - `run_bandit(repo_path) -> list[dict]` — same idea, `bandit -f json`.
   - Normalize both into one shape: `{file, line, rule_id, message, severity, source_tool}`.
   - Wire these into `scan_node`, replacing the stub.

2. **`git` tools** (`src/codeguard/tools/git_ops.py`)
   - `create_branch(repo_path, name)`
   - `apply_patch(repo_path, patch_text)` (or write the file directly and `git diff` to show the change — simpler and more reliable than asking the LLM to produce a perfect unified diff; discuss both approaches and pick one together)
   - `get_diff(repo_path)`
   - All subprocess calls: explicit timeout, captured stdout/stderr, non-zero exit codes turned into clear errors (never silently swallowed).

3. **`verify` tool** (`src/codeguard/tools/verify.py`)
   - `run_tests(repo_path) -> dict` — run `pytest -q --json-report` (or parse plain output) on the branch, return pass/fail + failure details.
   - Wire into `verify_node`, replacing the stub.

4. **Rewire `generate_fix_node`**
   - Now it must actually read the real file content (via your Phase 1 `read_file` tool) before proposing a patch — no more "fake content" shortcuts.

5. **Run the full pipeline against `sandbox_repo/`**
   - Watch it: scan for real issues → triage → propose a fix for the easiest one → apply on a branch → run the real test suite → report.
   - This is your first true end-to-end milestone. Expect it to fail in interesting ways the first few times — that's the point of building the retry edge in Phase 2.

## Concept notes

- **Why deterministic tools, not LLM "vibes," for scanning/verifying:** the LLM decides *what to do about* a finding; it should never be the thing deciding *whether tests passed*. Let code do what code is reliable at, and the model do what it's good at (reading messy signals, proposing solutions, explaining tradeoffs). This split is the single biggest reliability lever in real agentic systems.
- **Subprocess safety:** every tool here runs inside `sandbox_repo/` only, with an allow-list of commands and a timeout — tie this back to the "tool boundary" section of `docs/01_architecture.md`. This is a preview of Phase 5's guardrails, applied as you go rather than bolted on later.

## Done when

- [ ] All four tool modules work when called directly (write a quick manual test for each before wiring into the graph)
- [ ] Full graph run produces a real git branch with a real diff and a real pytest pass/fail result
- [ ] You can point to one case where the agent's proposed fix broke something, and explain why the test suite caught it

## Up next

`phase_4_memory_rag.md` — right now the agent only ever sees one file/finding at a time. We add retrieval so it can reason about cross-file context (e.g. "is this function used elsewhere before I rename it?").
