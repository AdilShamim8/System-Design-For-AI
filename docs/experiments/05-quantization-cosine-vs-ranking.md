# Experiment 05 — Quantization: output similarity vs ranking agreement

**Format:** research question · hypothesis · environment · configuration ·
baseline · metrics · sample size · results · limitations · reproduction.

## Research question

Does int8 symmetric quantization change *what the layer says* (output
cosine) or *what it ranks* (probe ordering) — and how do the two
diverge as precision drops to int4, or when outliers are clipped?

## Hypothesis

Cosine similarity (the number eval owners quote) stays near 1 at int8
because errors cancel in aggregate, while ranking agreement (Kendall
tau over close probes) collapses — similarity and ordering are
different axes and the second one carries the shipping risk. int4
falls off a cliff on both. Clipping outliers to p99 shrinks the scale
(finer quantization steps) but pays magnitude error on the clipped
weights themselves.

## Environment

- `labs/code/quantization` (seed 20261224), stdlib only, ~3 s.
- **Stated mock**: seeded 128×256 linear layer with 2% heavy-tailed
  outliers (×12 magnitude) — the shape that makes real quantization
  lossy. Never a production claim.

## Configuration

Symmetric per-tensor scales (max|w|/127 for int8, /15 for int4);
round-to-nearest; dequant at use. Clip variant: outliers clipped to
the 99th-percentile magnitude before quantization. 20 probes.

## Baseline

fp16 (identity).

## Metrics

Mean/min output cosine vs baseline; Kendall tau of probe rankings vs
baseline; max weight error; bytes (2/1/0.5 per weight).

## Sample size

20 probes per tier, deterministic single run.

## Results — [measured]

| Tier | Bytes | mean cos | min cos | tau | max w err |
|---|---:|---:|---:|---:|---:|
| fp16 | 65,536 | 1.000 | 1.000 | 1.000 | 0 |
| int8 | 32,768 | 0.9987 | — | **0.663** | 0.0136 |
| int4 | 16,384 | 0.850 | — | 0.032 | 0.2461 |
| int8+clip-p99 | 32,768 | 0.9075 | — | 0.547 | 2.8323 |

The divergence held: int8's cosine 0.9987 coexists with tau 0.663 —
"looks fine in eval" and "changes the leaderboard" are the same tier.
The clip trade held in both directions: scale shrinks 5.6× while the
clipped weights' own error explodes 200×.

## Limitations

One mock layer (single linear, no attention, no activation stack);
per-tensor symmetric only (per-channel/group quantization and
calibration are named but not measured); tau over 20 probes is a
coarse ordering signal; outlier rate fixed at 2%.

## Reproduction

```bash
python -m labs.code.quantization.run
python -m pytest tests/test_quantization.py -q
```
