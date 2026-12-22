# embeddings — B.3's vector-retrieval core, from scratch (and honestly)

The vector-search chapter's claim: "embeddings make semantic neighbors
geometric neighbors." This module makes the claim *testable* with a
deterministic surface embedding, brute-force cosine retrieval, a
chunk-size sweep, and an out-of-vocabulary demonstration.

## The embedding design story (the lesson inside the lesson)

A single-slot hash embedding was tried first and **retired**: at 32 dims,
distinct tokens collided into shared slots and *fabricated* similarity —
the query "password help" scored 0.533 against the premium-subscription
doc. A two-slot signed fingerprint was tried next and also scattered
(refunds → circuit breakers). The final design is the honest primitive:
**collision-free token identity** — one slot per vocabulary token
(vocab ~70 content tokens, dim 256, zero collisions in practice, checked
by a test), function words down-weighted 0.2×, L2-normalized. The
retirement story is in the code because hash collisions are a real
embedding-pipeline bug class (two tokens ≠ one meaning).

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Collision-free surface embedder** | what a bag-of-words vector actually is — and what hash collisions fabricate | B.3 |
| **Brute-force cosine retrieval** | the nearest-neighbor core every ANN index approximates | B.3, one-pager 05 |
| **Chunk-size sweep** | fact recall@5 at chunk sizes 1/3/5 over the same corpus | lab b5 (chunking) |
| **OOV demonstration** | all-content-OOV query retrieves at 0.008 similarity ≈ noise | B.3's "surface vs semantic" |

## Run

```bash
python -m labs.code.embeddings.run
python -m pytest tests/test_embeddings.py -q
```

## Seeded results (2026-12-22) — [measured]

- "how do refunds work" → top doc: *returns and refunds require the
  original receipt* (cosine 0.280).
- "password help" → top doc: *password reset uses a verification link*
  (cosine 0.248).
- OOV query ("RMA process for damaged goods") → top similarity **0.008**
  (retrieval rides on shared function words only — near-noise; a real
  embedding model would still map "RMA" near "returns", which is exactly
  the limit of this surface stand-in).
- Chunk sweep: fact recall@5 = 2/3 at sizes 1, 3, and 5 on this toy
  corpus (chunk granularity shifts *what* a hit means here; the toy
  result is honest — small corpora don't separate chunking strategies).

**The honest reading.** The cosine values are *small* (0.25-0.28 for the
right answers) because surface-token sharing is a weak signal — the
module says so; a real embedding model produces 0.7+ for semantic
neighbors. What this stand-in buys: determinism, zero dependencies, and
a testable ranking. What it can't do (and says it can't): map
out-of-vocabulary semantics. The chunking sweep on a 12-doc corpus is
labeled toy-grade, not a chunking-strategy claim.

## Interview connections

- **B.3**: "what does an embedding actually encode?" — run this and
  watch a bag-of-words rank by token overlap, then the OOV row.
- **lab b5**'s chunking discussion: the sweep's honest non-separation is
  the "small corpora can't answer chunking questions" evidence.
- **Q-GEN-4** (the embedding bank question): the collision story is the
  "what breaks when you hash carelessly" answer.

## Reproducibility

Deterministic (stable vocab ordering, no seeded RNG in the embedding
itself), stdlib only, <1s, no network. Results carry `[measured]`; the
"real model would do X" statements are clearly labeled as the module's
limits, not claims.
