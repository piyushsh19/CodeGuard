# CodeGuard — An Agentic DevOps Code-Review & Security-Triage Agent

**Status:** Phase 0 (setup) — intermediate-level build
**Stack:** Python, LangGraph + LangChain, Anthropic/OpenAI models, pytest, ruff, bandit

## The real-world problem

Every engineering team has the same backlog nobody wants to own:
- Hundreds of open lint/style warnings.
- Security scanner findings (bandit, semgrep, Dependabot) that pile up because triaging them takes longer than fixing them.
- PRs that sit because nobody has time for a careful first-pass review.

**CodeGuard** is an agent that does the *first pass* for a human engineer:
1. Scans a target repo (or a single PR diff).
2. Runs static analysis + security tools.
3. Triages findings by severity/confidence.
4. For the ones it's confident about, proposes a concrete code fix **and** a test that proves the fix works.
5. Writes everything to a human-readable report + a git branch/diff — **it never pushes or merges on its own**. A human always approves before anything lands.

This mirrors exactly the "Software Engineering & DevOps" production use case: *coding agents that inspect codebases, write and test code, and triage issues* — but scoped down to something you can build and fully understand in a few weeks, not a black box.

## Why this project (teaching goals)

Building this end-to-end will walk you through essentially every core concept in production agentic AI:

| Concept | Where you'll meet it |
|---|---|
| Agent loop (think → act → observe) | Phase 1 |
| Stateful multi-step planning (graphs, not just chains) | Phase 2 |
| Real tool use (shell, filesystem, static analyzers, test runners) | Phase 3 |
| Retrieval / memory over a codebase | Phase 4 |
| Guardrails, approval gates, sandboxing | Phase 5 |
| Observability, tracing, evaluation ("is the agent actually right?") | Phase 6 |
| Packaging + CI integration (so it runs on real PRs) | Phase 7 |
| Multi-agent orchestration (stretch) | Phase 8 |

Each phase has its own doc in `docs/phases/` with a step-by-step breakdown, the concept being taught, and a "done when" checklist. We build, run, and break things at every phase — not just read theory.

## Repo layout

```
AgenticAI/
├── README.md                  ← you are here
├── docs/
│   ├── 00_overview_and_ideas.md   ← the idea menu + why we picked this one
│   ├── 01_architecture.md         ← system design, diagrams, decisions log
│   └── phases/                    ← one doc per build phase, steps inside
├── src/
│   └── codeguard/
│       ├── agent/              ← agent loop / graph definitions
│       ├── tools/              ← tool wrappers (shell, static analysis, git)
│       ├── memory/             ← RAG / vector store over the target repo
│       └── graph/              ← LangGraph state machine
├── tests/                      ← tests for CodeGuard itself (not the target repo)
├── sandbox_repo/                ← a tiny throwaway repo we intentionally seed with bugs, to give the agent something real to fix
├── pyproject.toml
├── requirements.txt
├── .env.example
└── .gitignore
```

## How we'll work

1. We go phase by phase, in order. Each phase ends with something runnable.
2. Before writing code for a phase, I explain the concept and why it matters in production (not just for this toy agent).
3. You run things yourself in VS Code's terminal where possible — I'll tell you exactly what to run and what you should see.
4. We keep a running decision log in `docs/01_architecture.md` so you can see *why* choices were made, not just what they are.

## Next step

Open this folder in VS Code, then read `docs/00_overview_and_ideas.md` followed by `docs/phases/phase_0_setup.md` and let's get your environment running.
