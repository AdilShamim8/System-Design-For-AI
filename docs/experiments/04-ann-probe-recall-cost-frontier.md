# Experiment 04 — ANN probe dial: the recall/cost frontier

**Format:** research question · hypothesis · environment · configuration ·
baseline · metrics · sample size · results · limitations · reproduction.

## Research question

How does IVF probe count trade recall@10 against scan cost on clustered
vector data — and where is the knee (the position worth defaulting to)?

## Hypothesis

Recall rises monotonically with nprobe (more cells probed = more of
the true neighbors' cells examined) while cost rises ~linearly (each
probe adds its cell's candidates). On clustered data the first probe
should already be strong — cells approximate clusters — so the knee
should sit at a mid probe, not near the top.

## Environment

- `labs/code/ann_vs_exact` (seed 20261224), stdlib only, ~2 s.
- **Simulation** on synthetic clustered embeddings (30 clusters, 0.35
  noise), not a production index.

## Configuration

2,000 vectors, 64-d, cosine; 16 cells by seeded-centroid assignment;
nprobe ∈ {1, 4, 8, 16}; 100 queries; top-k = 10.

## Baseline

Exact full scan (perfect recall by construction).

## Metrics

Recall@10 (overlap with exact's top-10); candidates per query; the
fraction of the dataset scanned (the cost story — no latency wall
clock; scan fraction is the compute proxy).

## Sample size

100 queries per nprobe position, deterministic single run.

## Results — [measured]

| nprobe | Recall@10 | Candidates/query | Fraction scanned |
|---:|---:|---:|---:|
| 1 | 0.421 | 155 | 7.7% |
| 4 | 0.668 | 514 | 25.7% |
| 8 | **0.841** | 992 | **49.6%** |
| 16 | 1.000 | 2,000 | 100% |

The knee: nprobe=8 — 84% recall at half the scan. The hypothesis held
(monotone recall, near-linear cost, mid-probe knee on clustered data).

## Limitations

Clustered data flatters small probes (cells ≈ clusters); on uniform
data the knee moves up. Flat cells only: no HNSW graph (its
better-than-linear recall/cost frontier), no PQ compression (which
composes with IVF and is measured separately in `quantization`).
Single dataset shape and size; recall@10 only.

## Reproduction

```bash
python -m labs.code.ann_vs_exact.run
python -m pytest tests/test_ann_vs_exact.py -q
```
