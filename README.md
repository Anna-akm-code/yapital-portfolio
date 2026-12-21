# Yapital · Evidence-grounded writing

**[Try Yapital V2](https://yapitalv2.auruby.io/)  ·  [Watch the 41-second demo](media/yapital.mp4)  ·  [Explore the architecture](ARCHITECTURE.md)**

Yapital helps writers and small teams turn a brief into three draft options for a chosen channel. Paste your research and preview the relevant passages. When a draft makes a factual claim, you can inspect the supporting words before deciding what to publish.

| Studio selects the library policy from two references | Review connects “Three weeks” to the source |
|:---:|:---:|
| [![V2 Studio showing two pasted notes and one relevant passage](media/studio.png)](media/studio.png) | [![V2 draft with the supporting quote visible](media/review.png)](media/review.png) |

*Captured from the V2 interface in an isolated session with fictional notes, frozen embeddings and simulated model responses. [Demo transcript](media/DEMO.md).*

## What happens between paste and publish?

![Idea and text → chunking → Sentence Transformers → FAISS → context → OpenAI generation and review → validation → drafts](media/pipeline.svg)

- **Local retrieval.** Sentence Transformers encodes each request on CPU. Exact FAISS search keeps the small index local to that request. The preview needs no model API call.
- **Traceable claims.** Separate writing and review calls let the application check draft excerpts, passage IDs and source quotes in code. The writer still judges whether the evidence is convincing.
- **Bounded spending.** SQLite reserves both stages before the first call. Unknown usage keeps the reservation in place.

This repository contains the shared retrieval code and an independently runnable Python implementation of the generation and review flow with generic prompts. The [live product](https://yapitalv2.auruby.io/) adds a React workspace, author preferences and draft history.

## Evidence

| Experiment | Observed result | Scope |
|---|---|---|
| Current retrieval | **4/4** correct first matches | Two topics, two paraphrases, five passages. Native MiniLM and FAISS verified against replay. |
| Historical carousel comparison | **1/7 → 6/7** empirical slides fully covered | One paired audit. Retrieval and instructions changed together. |
| Historical trade-off | **33.488 → 38.296 s** · **$0.01315 → $0.02107** | Elapsed time and estimated API cost per three-draft run. |

[Evaluation design and limitations](EVALUATION.md) · [Finnish vegetable case study](examples/finland/CASE_STUDY.md)

## Run locally

Use Python 3.12 in a fresh virtual environment. After installation the default examples run offline without credentials.

```sh
git clone https://github.com/Anna-akm-code/yapital-portfolio.git
cd yapital-portfolio
python -m venv .venv
source .venv/bin/activate  # PowerShell uses .\.venv\Scripts\Activate.ps1
python -m pip install ".[test]"
python -m yapital demo
python -m yapital evaluate
python -m pytest -q
```

The demo sends both generic requests through the OpenAI SDK to an in-memory transport. Expect three simulated drafts linked to passage `p1`. Run `python -m yapital demo --case 1` to switch from library loans to astronomy.

For new text, install the CPU retrieval stack and download the pinned encoder once.

```sh
python -m pip install ".[semantic]"
python -m yapital download
python -m yapital evaluate --native
python -m yapital preview --idea "When are borrowed titles due back at the branch?" --references examples/library.txt
```

[Generation and validation](yapital/generation.py) · [Regression tests](tests/test_portfolio.py) · [Docker and deployment](DEPLOYMENT.md) · [CI](.github/workflows/ci.yml) · [Attribution](NOTICE.md)
