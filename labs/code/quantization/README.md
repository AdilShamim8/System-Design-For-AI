# quantization — the inference cost lever, measured on a stated mock

B.0/B.2 mention quantization; X.4's bill calls it "a stack discussion,
not a knob." This module turns the discussion into a measured trade:
**the quantization math is real** (symmetric per-tensor scaling,
round-to-nearest, dequantization at use) on a **stated mock model**
(a seeded 256×128 linear layer with the 2% heavy-tailed outliers that
make real quantization lossy). Never a claim about any production model.

## What it implements

| Tier | The decision | Where taught |
|---|---|---|
| **fp16** | the float baseline (identity) | B.0 |
| **int8** | symmetric scale = max\|w\|/127, round, dequant | lab b1's stack discussion |
| **int4** | 15 levels — the modern edge tier | B.2's librarian-cost tier |
| **int8 + clip-p99** | outliers clipped to the 99th percentile *before* quantization — the standard mitigation, and its honest cost | one-pager 03 |

## Run

```bash
python -m labs.code.quantization.run
python -m pytest tests/test_quantization.py -q
```

## Seeded results (2026-12-24, seed 20261224) — [measured]

20 probes through the layer; quality = output cosine vs fp16 and
ranking agreement (Kendall tau over probe orderings):

| Tier | Bytes | max weight err | mean cos | **tau** |
|---|---:|---:|---:|---:|
| fp16 | 65,536 | 0 | 1.000 | 1.000 |
| int8 | 32,768 | 0.0136 | 0.9987 | **0.663** |
| int4 | 16,384 | 0.2461 | 0.8500 | 0.032 |
| int8+clip-p99 | 32,768 | 2.8323 | 0.9075 | 0.547 |

**The reading, row by row.** int8 halves the bytes and keeps outputs
nearly identical (cos 0.9987) — yet ranking agreement falls to 0.66:
*outputs stay similar while ordering between close probes is fragile.*
That is the "looks fine in eval but changes the leaderboard" lesson
with numbers, and why eval suites (not cosine spot-checks) gate
quantization. int4 quarters the bytes and falls off the quality cliff
(cos 0.85, tau 0.03) — the tier where per-channel scales, group
quantization and calibration earn their keep (named in B.2, beyond this
module's symmetric-per-tensor scope). The clip variant is the honest
both-directions row: clipping the 2% outliers lets the scale shrink
5.6× but pays real magnitude error on the clipped weights themselves
(max err 2.83 vs 0.0136) — mitigation is a trade, not a free lunch.

## Interview connections

- **X.4** / Q-CC-9: answer "when do you quantize" with the bytes row
  *and* the tau row — cost halves, ranking fragility is the hidden
  price, and the gate is an eval, not a cosine.
- **lab b1** checkpoint 3: the module is the runnable sibling of the
  bill's "quantize/self-host — a stack discussion" line.
- **Q-B4** (RAG banks): the tau row is why retrieval *rerankers* are
  the sensitive spot for int8 in the stack.

## Reproducibility

Seed fixed (20261224), stdlib only, ~3s, no network. Real math on a
stated mock — the artifact says both. Artifact in
`docs/audit/artifacts/quantization.json`.
