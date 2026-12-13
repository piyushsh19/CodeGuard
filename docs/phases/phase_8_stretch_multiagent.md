# Phase 8 — Stretch: Multi-Agent Orchestration

**Goal (optional, after everything else is solid):** split CodeGuard's single graph into specialized sub-agents — e.g. a **Security Triage Agent**, a **Fix-Writer Agent**, and a **Test-Writer Agent** — coordinated by a **Supervisor Agent**, and honestly evaluate whether this is actually better than the single-agent version.

**Real-world problem slice:** this mirrors the "Internal Research & Knowledge Work" pattern (a lead agent spawning specialized sub-agents) applied back to the DevOps domain — and is a good bridge if you later want to build that kind of system too.

**Concept taught:** multi-agent coordination patterns (supervisor/worker vs. peer-to-peer handoff), and — just as importantly — when multi-agent is *not* worth the added complexity.

## Steps

1. **Identify genuine specialization boundaries**
   - Security triage needs different context/prompting than "write a test for this fix." Splitting makes sense where the sub-tasks genuinely benefit from different system prompts, tools, or even different models (e.g. a cheaper/faster model for simple style fixes, a stronger model reserved for security-related changes).

2. **Supervisor pattern**
   - A top-level LangGraph node (or graph-of-graphs) routes each finding to the right sub-agent based on triage category, collects their outputs, and reassembles the report.

3. **Shared state vs. isolated state**
   - Decide what each sub-agent needs to see vs. what should stay isolated (e.g. does the Test-Writer Agent need the Security Agent's full reasoning, or just the final patch?). This is the main new failure mode in multi-agent systems: context bleeding or context starvation between agents.

4. **Re-run your Phase 6 eval suite**
   - Compare precision/recall/false-fix-rate and cost/latency against the single-agent version. This is the step most multi-agent tutorials skip, and it's the one that actually tells you whether the added complexity was worth it.

5. **Write up the honest comparison**
   - Add a section to `docs/01_architecture.md`: did multi-agent help, hurt, or make no measurable difference for this problem size? This is a genuinely open question in the field right now, not a solved one — your own measured answer is worth more than a received opinion.

## Concept notes

- **Multi-agent is a cost/complexity tradeoff, not automatically "more advanced" or "better."** A lot of production systems that look multi-agent from the outside are a single well-structured graph underneath (exactly what you built in Phase 2). Only reach for real multi-agent coordination when specialization or isolation genuinely earns its cost — this phase exists so you learn that distinction from your own data, not from a blog post.

## Done when

- [ ] You have a working supervisor + ≥2 specialized sub-agents
- [ ] You have eval numbers for both architectures, side by side
- [ ] You can argue the actual tradeoff from your own results, not received wisdom
