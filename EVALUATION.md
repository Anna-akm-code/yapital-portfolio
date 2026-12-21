# Evaluation

[Overview](README.md) · [Runnable evaluator](yapital/evaluation.py) · [Regression suite](tests/test_portfolio.py)

## Current retrieval

Run `python -m yapital evaluate`. Each question competes against the same five short, synthetic notes. The distractors concern pottery, music and sailing. The expected passage is fixed before scoring. A hit means rank one equals the expected ID after filtering.

| Query | Passage | Cosine |
|---|---:|---:|
| How long can readers borrow library books? | p1 | 0.8010 |
| How does the space telescope observe distant galaxies? | p4 | 0.7509 |
| When are borrowed titles due back at the branch? | p1 | 0.3495 |
| Photographing faraway stars with an orbiting observatory | p4 | 0.5517 |

**Observed in replay** — 4/4 top matches. The [fixture](yapital/data/vectors.json) contains 384-dimensional unit vectors computed with the pinned MiniLM tokenizer and weights using a NumPy forward pass, mean pooling and normalization. Components are rounded to seven decimal places. Replay uses a dot product and rejects unknown text. These four related checks do not estimate general retrieval accuracy.

**Observed with native retrieval**. [GitHub Actions](https://github.com/Anna-akm-code/yapital-portfolio/actions/runs/50864770700) ran the same four queries on a fresh Python 3.12 CPU environment with Sentence Transformers 6.3.0 and FAISS 1.16.1. All four expected passages ranked first. Scores agreed with replay to four decimal places. All 18 tests passed, including the native ranking check.

**Native reproduction** — follow the [installation steps](README.md) and run `python -m yapital evaluate --native` followed by `python -m pytest -q`. This replaces the frozen vectors and Python scoring with Sentence Transformers and FAISS. The test compares each score within 0.001 and requires all four top matches. Without the verified weights, that test skips.

## Historical paired experiment

On 17 December 2026, two paid runs used the same question, author context and short Instagram carousel settings. The baseline ran first. The second run added five ranked research notes, grounding instructions and claim fields. Each run used one writing and one review call with no retries.

| Observed | Baseline | With research |
|---|---:|---:|
| Drafts / slides | 3 / 14 | 3 / 15 |
| Writer tokens in / out | 1,236 / 470 | 2,229 / 508 |
| Review tokens in / out | 2,028 / 566 | 3,197 / 1,284 |
| Total tokens | 4,300 | 7,218 |
| Writer / review seconds | 20.778 / 12.038 | 15.816 / 21.834 |
| Elapsed seconds | 33.488 | 38.296 |
| Estimated USD | 0.01315275 | 0.02106650 |
| Fully covered empirical slides | 1/7 | 6/7 |

The post-run assistant audit used the same five notes for both arms. Every material assertion on an empirical slide had to be covered, including implied geography. Questions, procedures, repetitions, judgments and methodological caveats were excluded. [Slide-level analysis](examples/finland/CASE_STUDY.md) explains the failures.

Separately, the model labelled 14 of 18 research claims supported, three uncertain and one unsupported. The evaluator resolves all 17 supplied IDs against the evidence set. The earlier baseline review had no equivalent claim denominator. No human preference ratings were collected.

Elapsed time includes submission and polling after warmup. Estimates use recorded token pricing including cache writes. The combined estimate was $0.03421925 against $1.12072 reserved. Billing reconciliation was outside the experiment. A single pair cannot separate instruction effects from retrieval or characterize typical latency. These figures describe the historical experiment only.

## What the tests establish

The [sanitized measurements](yapital/data/finland.json) reproduce totals, slide coverage and reference counts. They omit the private context and raw generations, so the editorial judgments cannot be independently re-scored here. The SDK tests use simulated responses to exercise both prompts, structured parsing, wrong citations, missing usage, excessive usage and concurrent reservations. Model quality and actual provider charges require separate live measurements.
