# Phase 1 — The Smallest Real Agent Loop

**Goal:** a single Python script that: reads a file via a tool call, lets the LLM decide what to do, and acts on it. No LangGraph yet — just the raw `think → act → observe` loop, so you see what frameworks are abstracting away.

**Real-world problem slice:** "given one Python file, tell me what's wrong with it and why" — the smallest useful unit of what CodeGuard eventually does across a whole repo.

**Concept taught:** the ReAct pattern (Reason + Act), tool-calling format, and why agents need an explicit stop condition.

## Steps

1. **Write the sandbox file the agent will look at**
   - `sandbox_repo/app.py` — a ~30-line Python file with 2-3 obvious issues (see Phase 0 step 5).

2. **Define one tool: `read_file(path: str) -> str`**
   - Just opens and returns file contents. This is the tool-calling "hello world."
   - Use LangChain's `@tool` decorator — teaches you the schema LLMs see for tool calls (name, description, args schema) which is the same shape used by every major provider now.

3. **Write the raw loop (no graph)**
   - System prompt: "You are a code reviewer. You have a `read_file` tool. Find real issues in the given file and explain each one."
   - Call the model with the tool bound, let it call `read_file`, feed the result back, get the final answer.
   - Print every intermediate step (tool call requested, tool result, final answer) — *visibility first*, polish later.

4. **Run it against `sandbox_repo/app.py`**
   - Confirm the model actually calls the tool (doesn't just hallucinate file contents from the path name — this happens more than you'd expect, and is a great first lesson in why you verify, not trust).

5. **Break it on purpose**
   - Point it at a path that doesn't exist. Does your loop handle the tool error gracefully, or crash? Add basic error handling — this is your first guardrail.

## Concept notes (read before building)

- **Why "tools" instead of just asking the model to know things:** the model has no access to your filesystem. Tools are the *only* bridge between the model's reasoning and real actions/data. Every production agent is fundamentally "an LLM + a curated set of tools + a loop."
- **Why print every step:** in production, this becomes your trace/observability layer (Phase 6). Building the habit now of never trusting an agent's final answer without seeing its intermediate steps will save you real debugging pain later.

## Done when

- [ ] Script runs end-to-end against `sandbox_repo/app.py` and correctly identifies the planted issues
- [ ] You can explain, without looking it up, what a "tool call" actually looks like in the raw API response (not just "the model uses a tool")
- [ ] Bad input (missing file) is handled without a crash

## Up next

`phase_2_langgraph_planning.md` — turn this single loop into an explicit multi-step graph (scan → triage → fix → verify), and see why that structure matters once there's more than one step.
