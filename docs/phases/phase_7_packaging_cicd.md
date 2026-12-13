# Phase 7 — Packaging & CI Integration

**Goal:** turn CodeGuard from "a script I run locally" into something that could run as part of a real team's workflow — a proper CLI, optionally a small API, and a GitHub Actions workflow that runs it on PRs.

**Real-world problem slice:** this is the step that makes the project actually match the production use case it's modeled on — "triages security incidents, manages infrastructure" agents run in pipelines, not in someone's terminal.

**Concept taught:** productionizing an agent — packaging, config management, and wiring an agent into existing engineering workflows (CI/CD) rather than it being a standalone tool.

## Steps

1. **CLI polish**
   - `codeguard scan <repo_path> [--interactive] [--max-findings N]` using `click` or `argparse` + `rich` for readable output.
   - Proper exit codes (CI systems key off these): 0 = clean or only-flagged-for-human, 1 = agent error, 2 = it auto-fixed something and left it on a branch for review.

2. **Config file**
   - `codeguard.yaml` in a target repo: confidence thresholds, allow-listed commands, max findings — everything from Phase 5's guardrails, made configurable per-repo instead of hardcoded.

3. **(Optional) a minimal FastAPI wrapper**
   - Since you already know FastAPI: `POST /scan {repo_url}` → clones, runs CodeGuard, returns the report + branch name. This is what lets a future Slack bot or dashboard trigger it. Keep it thin — it's a trigger, not where the logic lives.

4. **GitHub Actions workflow**
   - On `pull_request`: checkout the repo, run `codeguard scan . --max-findings 5`, upload the Markdown report as a PR comment or workflow artifact.
   - This closes the loop on the original production use case: an agent that "triages security incidents" as part of the actual engineering workflow, not a side tool.

5. **README for CodeGuard itself**
   - Not your project's planning README (which already exists) — a user-facing one: how someone else would install and run CodeGuard on their own repo. Writing this forces you to notice every rough edge/assumption you've been quietly relying on.

## Concept notes

- **An agent that only runs manually isn't finished — it isn't integrated.** The last mile of real agentic systems is almost always "wire it into the tool people already use" (CI, Slack, a ticketing system), not more agent capability.
- **Config over hardcoding** is what lets the *same* agent run safely across different repos/teams with different risk tolerances, without touching code each time.

## Done when

- [ ] `codeguard scan` works as a real CLI with sensible exit codes
- [ ] A test PR on a scratch GitHub repo gets a CodeGuard comment/report from the Actions workflow
- [ ] You could hand this repo to another engineer and they could run it from the README alone

## Up next (stretch)

`phase_8_stretch_multiagent.md` — split "security triage" and "test-writing" into separate specialized agents coordinated by a supervisor, and compare it honestly against the single-agent version you just built.
