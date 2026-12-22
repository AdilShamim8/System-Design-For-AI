# semantic_cache — B.4's exact/semantic cache split, with the failure mode shown

Makes runnable the cache chapter's central trade: a semantic cache raises
the hit rate by serving *similar* queries from cache — and the same
mechanism that produces hits produces **false serves**. This module
demonstrates both, at three operating points.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Exact cache** | the safe baseline: string-equality hits | B.4 |
| **Semantic cache** | embed query, serve when cosine ≥ tau | B.4's "the cache that trades accuracy for latency" |
| **The trap pair** | "cancel my account **and** delete it" vs "cancel my account **cannot** delete it" — opposite intents, cosine 1.0 | B.4's "when the cache serves the wrong answer" |

## Run

```bash
python -m labs.code.semantic_cache.run
python -m pytest tests/test_semantic_cache.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

Over a 39-query stream (6 paraphrase families, 8 singletons, the trap):

| tau | hit rate | semantic hits | false serves |
|---:|---:|---:|---:|
| 0.90 | 0.1579 | 4 | **1** |
| 0.95 | 0.1579 | 4 | **1** |
| 0.98 | 0.1579 | 4 | **1** |

**The honest reading, in one paragraph.** On this stream the paraphrase
similarities sit above 0.98, so the three tau operating points all hit
the same (0.1579) — tau cannot trim what is already above its ceiling,
and the README reports that rather than engineering a split-looking
table. The false serve **does not go away at any tau**: the trap pair
embeds at cosine 1.0 (the deliberate collision: the negation word is
invisible to surface similarity), so a threshold cannot defend against
it. A real
embedding model also struggles with one-word intent negations — that is
the lesson B.4 teaches and this module now shows: **the tau knob trades
latency against sloppy hits; it does not make the cache correct.** Correct
answers to intent-flipping queries need an intent signal the cache
doesn't have.

## The honest-labeling detail

The embedding is a deterministic hashed bag-of-words (the hybrid_search
trick), dim 24. The trap collision is *documented and deliberate*, not
pretended to be a discovered model property: the module says so in the
docstring, the README says so here. What's `[measured]` is the behavior
(hit rates, false-serve counts) under the seeded stream; the tau
defaults (0.90/0.95/0.98) are `[heuristic]` field conventions.

## Interview connections

- **Q-BR-6** (the caching bank question): run this, then answer with the
  trade table in hand.
- **B.4**'s cache chapter: the "when is a wrong-but-fast answer
  acceptable" call — the product decision.
- **Mock 5** (the latency-mock's curveball): "what breaks" = the trap row.

## Reproducibility

Seed fixed (20261222), stdlib only, <1s, no network.
