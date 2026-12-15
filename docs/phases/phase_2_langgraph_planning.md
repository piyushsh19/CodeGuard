# Phase 2 — Multi-Step Planning with LangGraph

**Goal:** replace the single loop from Phase 1 with an explicit `StateGraph`: `scan → triage → generate_fix → verify → report`, matching the architecture diagram in `docs/01_architecture.md`.

**Real-world problem slice:** CodeGuard now handles a *whole repo's* findings, not one file, and makes an explicit decision per finding (fix it / skip it / flag for human) instead of one giant free-form answer.

**Concept taught:** state machines for agents, conditional edges (branching logic), and why "plan then act" beats "act and hope" once a task has multiple stages.

## Steps

1. **Define `CodeGuardState`** (from `docs/01_architecture.md`) as a `TypedDict` in `src/codeguard/graph/state.py`.

2. **Build nodes as plain functions** `(state) -> partial_state_update`:
   - `scan_node` — stub for now (returns hardcoded fake findings); real scanners come in Phase 3.
   - `triage_node` — LLM call: given raw findings, output a ranked/grouped list with a confidence score and category (style / security / logic) per finding. Force structured output (JSON schema or LangChain's `.with_structured_output()`) — this is your first lesson in why free-text LLM output is unreliable for anything downstream code needs to parse.
   - `generate_fix_node` — LLM call: given one finding + the file content, produce a patch + a test.
   - `verify_node` — stub for now; implemented to fail on attempt 0 and pass on attempt ≥ 1 (not "always pass" as originally planned) so the retry edge actually fires during this phase instead of being untested until Phase 3. Real test execution comes in Phase 3.
   - `report_node` — assembles a Markdown summary from everything in state.

3. **Wire the graph**
   - `scan → triage → generate_fix → verify`
   - Conditional edge after `verify`: if pass → `report`; if fail and `attempt_count < 2` → back to `generate_fix` (retry); if fail and attempts exhausted → `report` with a "needs human" flag.
   - This conditional retry loop is the whole reason we use a graph instead of a chain — a linear chain can't express "try again, but only twice."

4. **Run the graph end-to-end** with stub scan/verify nodes, real triage/fix nodes, and inspect the final state object.

5. **Visualize it** — LangGraph can export a Mermaid diagram of your graph. Generate it and compare it to the architecture diagram you wrote at project start. (Teaches you to keep design docs and code in sync, not just a one-time plan.)

## Concept notes

- **Chains vs. graphs:** a chain is "step 1 always leads to step 2." A graph lets *the data* decide what happens next (conditional edges). Almost every real agentic workflow needs this once there's more than a trivial number of steps.
- **Structured output matters more than it seems:** once `triage_node`'s output feeds `generate_fix_node` as code, "the LLM said something roughly JSON-shaped" isn't good enough — it has to actually parse, every time, or your whole pipeline breaks. This is one of the most common real-world agent failure points.

## Done when

- [ ] Full graph runs on stub scan/verify data without errors
- [ ] You can explain the retry edge out loud: what triggers it, what stops it from looping forever
- [ ] You've looked at the Mermaid diagram LangGraph generates and it matches your mental model

## Up next

`phase_3_real_tool_integrations.md` — replace the `scan` and `verify` stubs with real `ruff`/`bandit`/`pytest`/`git` calls. This is where the agent starts doing something genuinely useful instead of working on fake data.
