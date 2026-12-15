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
   - ✅ Done — qwen2.5:7b called `read_file` correctly and caught all 3 planted bugs.
   - ⚠️ Caveat found: `app.py`'s own docstring describes the bugs in plain English, so this run doesn't prove real detection vs. transcription. Hence step 4b below.

4b. **Blind re-test: `sandbox_repo/billing.py`**
   - Same 3 bug categories (unused import, `eval()` security issue, an off-by-one logic bug in `average_order_value`), but the docstring does **not** describe them — confirmed real with ruff/bandit/a manual run first (see `docs/01_architecture.md` decision log if you want the numbers).
   - Run: `python -m codeguard.agent.phase1_loop sandbox_repo/billing.py`
   - This is the real test of whether the model can *find* issues, not just repeat a description of them.

5. **Break it on purpose**
   - Point it at a path that doesn't exist: `python -m codeguard.agent.phase1_loop sandbox_repo/does_not_exist.py`
   - Does your loop handle the tool error gracefully, or crash? Our `read_file` tool returns an `"ERROR: ..."` string instead of raising, specifically so the model sees it as an observation and can react — confirm it actually does react sensibly instead of inventing content.

## Concept notes (read before building)

- **Why "tools" instead of just asking the model to know things:** the model has no access to your filesystem. Tools are the *only* bridge between the model's reasoning and real actions/data. Every production agent is fundamentally "an LLM + a curated set of tools + a loop."
- **Why print every step:** in production, this becomes your trace/observability layer (Phase 6). Building the habit now of never trusting an agent's final answer without seeing its intermediate steps will save you real debugging pain later.

## Done when

- [x] Script runs end-to-end against `sandbox_repo/app.py` and correctly identifies the planted issues
- [x] Confirmed against `sandbox_repo/billing.py` (no bug descriptions given away) that detection is real, not transcription
- [x] You can explain, without looking it up, what a "tool call" actually looks like in the raw API response (not just "the model uses a tool")
- [x] Bad input (missing file) is handled without a crash — `read_file` returns an `"ERROR: ..."` string, the model reported it plainly instead of inventing content

## Results and what they teach us (recorded here, not just in chat)

Running against `qwen2.5:7b` locally:

- **Real detection confirmed.** On the blind file it correctly found the `eval()` security issue, the off-by-one in `average_order_value`, and both unused imports, with no hints in the docstring.
- **Finding #1 for Phase 2:** it also raised a non-issue and a debatable style opinion with the *same confidence* as the real bugs, in one undifferentiated paragraph. Free-text output can't be sorted into "definite bug" vs. "opinion" by downstream code. This is exactly why Phase 2's triage node forces **structured output** (a category + confidence score per finding) instead of a prose list.
- **Finding #2 for Phase 2/3:** when asked to show corrected code, it silently dropped the module docstring's opening `"""` in its rewrite. A free-hand full-file rewrite from a 7B model isn't reliable enough to apply directly as a patch. This is why Phase 3's fix-application approach will lean on programmatic file edits where possible, not "ask the model to retype the whole file correctly."

## Up next

`phase_2_langgraph_planning.md` — turn this single loop into an explicit multi-step graph (scan → triage → fix → verify), and see why that structure matters once there's more than one step.
