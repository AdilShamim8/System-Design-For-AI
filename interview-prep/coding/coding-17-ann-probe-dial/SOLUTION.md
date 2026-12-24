# Coding 17 — Solution & Rubric

## The reference implementation

`labs/code/ann_vs_exact/run.py` (run it; the artifact carries the
table).

## The numbers (seeded, 2026-12-24)

| nprobe | recall@10 | scanned |
|---:|---:|---:|
| 1 | 0.421 | 7.7% |
| 4 | 0.668 | 25.7% |
| 8 | **0.841** | **49.6%** |
| 16 | 1.000 | 100% |

## Rubric

| Signal | Looks like | Pts |
|---|---|---:|
| Exact baseline correct | full scan, distinct top-k | 10 |
| IVF probe mechanism right | cells by centroid; probe nearest; rank by true cos | 15 |
| Dial measured at all 4 positions | monotone recall + cost table | 15 |
| Knee named with numbers | 8: 84% at half-scan | 10 |
| Data-shape honesty | clustered strength; uniform knee moves | 10 |

**60/60**: the default probe position is a relevance decision the
latency demo hides; the candidate who shows the whole dial owns it.
