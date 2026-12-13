# 00 — Overview & Idea Menu

## The use-case landscape we're drawing from

You came in with this list of production agentic AI categories:

- Software Engineering & DevOps
- Customer Operations & E-Commerce
- Finance, Procurement & Back Office
- Supply Chain & Manufacturing
- Internal Research & Knowledge Work
- Healthcare & Legal

For an **intermediate** builder, the goal is a project that:
- Solves one real, narrow problem end-to-end (not a vague "AI agent for X").
- Forces you through the full stack: tool use → planning → memory → guardrails → evaluation → deployment.
- Produces something you can show in a portfolio/interview and explain line by line.

## Ideas that were on the table

1. **DevOps / Code agent — CodeGuard** *(chosen)*
   Scans a repo, runs static/security analysis, triages findings, proposes fixes + tests, writes a human-reviewable report and diff.
   *Why it's a good intermediate project:* bounded input (a repo), bounded output (a diff + report), clear success metric (did the fix pass tests without breaking others), and it naturally needs every concept in the table in the README.

2. **Customer support triage agent**
   Classifies tickets, drafts responses, escalates low-confidence cases to a human queue.
   Good for: RAG over a knowledge base, confidence-based routing. Weaker for: doesn't force you to learn "write + execute + verify code," which is the single highest-value agentic skill right now.

3. **Finance/invoice reconciliation agent**
   Extracts structured data from invoices/POs, reconciles against a ledger, flags mismatches/fraud signals.
   Good for: structured extraction, validation pipelines, audit trails. Weaker for: needs synthetic financial data to be realistic, less code-level depth.

4. **Multi-agent research & report system**
   A lead agent spawns researcher sub-agents, gathers data, synthesizes a report.
   Good for: multi-agent orchestration, memory. Weaker as a *first* project: multi-agent coordination is better learned after you've mastered a single agent's loop (that's why it's Phase 8 stretch goal here, not the whole project).

We picked **#1** because it's the best teaching vehicle and maps most directly onto what's actually in production today (coding agents are the most mature, highest-adoption agentic category as of late 2025/2026).

## What "done" looks like (v1 scope)

Given a local git repo path, CodeGuard will:

1. Run `ruff` (style/lint) and `bandit` (security) over it.
2. Use an LLM to triage findings: ignore noise, group related findings, rank by real risk.
3. For high-confidence, low-risk findings, generate a patch + a pytest test that exercises the fix.
4. Apply the patch **only to a new git branch**, run the full test suite there, and report pass/fail.
5. Produce a Markdown report summarizing: what was found, what was fixed, what needs a human, and why.
6. Never: push to a remote, open a PR, or modify `main`/`master` — all of that is a human action, on purpose (see Phase 5, guardrails).

## Explicitly out of scope for v1 (future stretch)

- Running on a real production monorepo (we build/test against a small seeded sandbox repo first).
- Auto-merging anything.
- Multi-language support (we start Python-only, since the agent itself is in Python — eating our own dog food).
- A fancy UI (CLI + Markdown report first; a small FastAPI/dashboard is a stretch in Phase 7).

## Decision log

| Date | Decision | Reason |
|---|---|---|
| Day 0 | Chose DevOps/code agent over support/finance/research agent | Best forces full agentic stack; matches your SWE background |
| Day 0 | Python + LangGraph (not raw API, not TypeScript) | LangGraph gives real state-machine patterns used in production without hiding the agent loop; Python matches target codebases |
| Day 0 | CLI-first, FastAPI/dashboard later | Don't build UI before the agent is trustworthy |
