# Phase 4 — Memory & Retrieval Over the Codebase

**Goal:** give the agent the ability to answer "where else is this used?" / "what does this function actually do?" across the whole repo, not just the one file it's currently editing.

**Real-world problem slice:** a huge class of bad automated fixes happens because the agent only looked at one file. Real code review requires cross-file context — e.g., don't rename a function without checking its call sites.

**Concept taught:** RAG (retrieval-augmented generation) fundamentals — chunking, embeddings, vector search — applied to code instead of documents, plus simple conversational memory across graph runs.

## Steps

1. **Chunk the repo**
   - Walk `repo_path`, split each file into chunks (function/class-level chunking is better for code than fixed-size text chunking — discuss why).
   - Store `{file, start_line, end_line, content}` per chunk.

2. **Embed + index**
   - Use a local/simple vector store to start (e.g. `Chroma` or even an in-memory FAISS index) — no need for a hosted vector DB at this stage.
   - Embed each chunk with an embeddings model.

3. **Add a `search_codebase(query: str) -> list[chunk]` tool**
   - Wire it into `generate_fix_node` so the agent can look up usages/related code before proposing a change.

4. **Re-index on change**
   - After CodeGuard applies a fix to a branch, decide: do we re-index immediately, or only at the start of each run? (Discuss the tradeoff — staleness vs. cost — and make a call, logged in the architecture decision log.)

5. **Add short-term run memory**
   - Carry a running "what have I already tried for this finding" note in state, so a retry (Phase 2's retry edge) doesn't propose the exact same failed fix again.

## Concept notes

- **RAG is a retrieval problem first, a generation problem second.** Most real-world RAG failures are bad chunking/retrieval, not the LLM "not being smart enough." Spend your debugging time on "did we retrieve the right chunk" before touching prompts.
- **Code-aware chunking vs. generic text chunking:** splitting a function in half mid-body produces useless chunks. This is worth doing properly even in a learning project, because it's the #1 practical difference between toy RAG and code-RAG.

## Done when

- [ ] `search_codebase` returns relevant chunks for a cross-file query on `sandbox_repo/` (expand the sandbox repo to 3-4 files with some real cross-file calls, if it's still a single file)
- [ ] You can demonstrate one case where retrieval changed the agent's proposed fix for the better (e.g. it found a second call site it would otherwise have broken)
- [ ] You can explain the staleness/cost tradeoff decision you made, out loud

## Up next

`phase_5_guardrails_human_in_loop.md` — now that the agent is genuinely capable of changing code on its own, we lock down exactly what it's allowed to do unsupervised, and build the human approval gate for everything else.
