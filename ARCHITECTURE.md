# Architecture

[Overview](README.md) · [Evaluation](EVALUATION.md) · [Deployment](DEPLOYMENT.md)

![Current reference path, clockwise from the brief to checked drafts](media/pipeline.svg)

## A request through Studio

1. **Brief.** A writer chooses a channel and format in the React client. An optional text area accepts up to 12,000 characters. Collapsing it keeps the text included. Clearing it skips retrieval. The public [CLI](yapital/__main__.py) accepts a UTF-8 file as the equivalent of pasted text.
2. **Passages.** [references.py](yapital/references.py) respects blank-line boundaries, splits each source into 75-word windows and caps each piece at 600 characters. Exact duplicates collapse. At most 48 distinct pieces get request-local IDs.
3. **Encoding.** [search.py](yapital/research/search.py) loads all-MiniLM-L6-v2 on CPU after checking the [pinned files](yapital/research/weights.py). Sentence Transformers normalizes the query and passage vectors. Only the encoder is cached. Truncation by the tokenizer remains possible for dense text.
4. **Ranking.** FAISS IndexFlatIP gives exact cosine ordering for unit vectors. At this scale an exhaustive scan is small and avoids a shared vector store. Keep at most three hits scoring at least 0.18. This heuristic screens for topical relevance. It cannot establish factual accuracy. Zero matches stop the request before reservation.
5. **Context.** Preview returns the matches. Generation recomputes them from the current input. The public [writer](yapital/generation.py) serializes the idea and matching IDs and text as JSON, separate from fixed instructions. It exposes no tools. The review call also receives the three drafts. Instruction separation reduces risk from hostile pasted text, which remains untrusted.
6. **Inference.** The product uses a writer followed by technical review. The example uses one configurable OpenAI model for both stages and a generic schema for each. Pydantic generates strict JSON Schema for the Responses API and validates completed responses locally. The SDK has retries disabled. The offline [transport](yapital/replay.py) replaces only the network response for these requests.
7. **Attribution.** Each excerpt must occur exactly once in the specified draft. A supported claim requires a known passage and an exact nonempty quote. The example rejects broken links. V2 marks an invalid match unsupported for review. Review flags can miss claims or misjudge entailment. A human decides whether to use the draft.
8. **State.** V2 stores drafts and selected evidence in the visitor workspace. My voice applies individually approved preferences. My content lets the visitor return to drafts. The example returns JSON and keeps only amounts and random reservation IDs in the [local ledger](yapital/budget.py).

## Boundaries

| Component | Live V2 | Public engineering example |
|---|---|---|
| Entry point | React, FastAPI session gateway | CLI, read-only FastAPI demo |
| Reference search | Pasted text, MiniLM and FAISS | Same search primitives, optional fixture replay |
| Personalization | Approved preferences and workspace context | Generic task and evidence only |
| Outputs | Channel-specific drafts and review | Three strings and typed claim records |
| Budget | Server ledger and model-specific quotes | One local wallet, operator-supplied rate |

The [historical library](yapital/research/collect.py) separately collects a fixed bibliography, validates DOIs and titles, and persists vectors in SQLite for comparison against keyword overlap. Studio never queries that library. The [case study](examples/finland/CASE_STUDY.md) explains why that distinction matters.
