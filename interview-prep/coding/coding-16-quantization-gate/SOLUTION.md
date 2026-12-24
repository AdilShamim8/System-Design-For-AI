# Coding 16 — Solution & Rubric

## The reference implementation

`labs/code/quantization/run.py` (run it; the artifact carries the
numbers). The math: `quantize_symmetric(w, 255)` with the scale/2
rounding bound.

## The numbers (seeded, 2026-12-24)

| Tier | Bytes | mean cos | tau |
|---|---:|---:|---:|
| fp16 | 65,536 | 1.000 | 1.000 |
| int8 | 32,768 | 0.9987 | **0.663** |
| int4 | 16,384 | 0.850 | 0.032 |
| int8+clip-p99 | 32,768 | 0.9075 | 0.547 |

## Rubric

| Signal | Looks like | Pts |
|---|---|---:|
| Symmetric math correct | scale/2 bound asserted | 10 |
| Cosine near-1 for int8 measured | ~0.999 shown | 10 |
| The tau row measured and NAMED | ~0.66 = ordering fragility | 15 |
| int4 cliff shown | cos and tau both collapse | 10 |
| Clip trade in BOTH directions | scale win + magnitude error explosion | 15 |
| Ship decision references eval gates | not cosines; reranker named unsafe | 10 |

**60/60 (guideline 70**: the screen's core is step 3 — the candidate
who measures only cosine ships the leaderboard change. The one who
measures tau knows why eval suites gate quantization).

*Scoring note: the rubric grid totals 60 core + 10 narration-quality
guideline; treat 60 as full marks on substance.*
