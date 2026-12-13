# Phase 6 — Observability & Evaluation

**Goal:** stop eyeballing whether the agent "seems to work" and build an actual measurement of its quality, plus full tracing of every run.

**Real-world problem slice:** the question every engineering lead asks about an agent before approving it for real use isn't "does it work" — it's "how do you know, and what happens when it's wrong." This phase is your answer.

**Concept taught:** LLM observability/tracing, and building a lightweight eval harness (the thing most tutorials skip, and most production incidents trace back to not having).

## Steps

1. **Tracing with LangSmith (or structured local logging if you'd rather stay offline)**
   - Every node run, every tool call, every LLM call: input, output, latency, token usage.
   - Tag each run with a run ID so you can pull up "what exactly happened" for any report CodeGuard produced.

2. **Build an eval set**
   - Expand `sandbox_repo/` into a small but varied set of planted issues (5-10), each with a *known correct outcome* (should it be auto-fixed? flagged? ignored as a false positive?).
   - This is your ground truth — without it, you're just guessing whether changes to prompts/graph logic made things better or worse.

3. **Write the eval script**
   - Run CodeGuard against the eval repo, compare its verdicts to ground truth.
   - Metrics: precision (of what it flagged as fixable, how much was actually correct), recall (of what should've been caught, how much was), false-fix rate (did it ever break something that was previously passing).

4. **Regression-test your prompts**
   - Before any change to a system prompt or graph structure, run the eval. This is "unit testing for agent behavior" — the discipline that separates a project that stays reliable as you iterate from one that silently regresses.

5. **Cost/latency tracking**
   - Log total tokens + wall-clock time per run. In production this is a real constraint, not a nice-to-have — add it now while it's cheap to add.

## Concept notes

- **Evals are the part of agentic AI that doesn't show up in demos but decides whether something ships.** Most of the gap between "impressive agent I saw on X/YouTube" and "agent running in production at a real company" is: the production one has an eval suite the demo doesn't.
- **Tracing is for debugging failures, evals are for measuring quality overall** — you need both; they answer different questions ("what went wrong in this one run" vs. "is the system good").

## Done when

- [ ] You can pull up a full trace for any run and explain each step without re-running it
- [ ] Your eval script produces precision/recall/false-fix-rate numbers on the eval repo
- [ ] You've made at least one prompt/graph change, re-run the eval, and compared before/after numbers

## Up next

`phase_7_packaging_cicd.md` — package this as something that could actually run in a CI pipeline against real PRs, not just manually from your terminal.
