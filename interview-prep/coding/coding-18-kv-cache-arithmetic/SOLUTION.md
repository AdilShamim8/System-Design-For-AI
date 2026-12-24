# Coding 18 — Solution & Rubric

## The reference implementation

`labs/code/kv_cache/run.py` (run it; the artifact carries the
numbers).

## The numbers (deterministic, 2026-12-24)

| Config | Prefill tokens | Attention pairs | Ratio |
|---|---:|---:|---:|
| no_cache | 710 | 863,100 | — |
| cached | 130 | 414,700 | 2.1× |

## Rubric

| Signal | Looks like | Pts |
|---|---|---:|
| Two phases modeled explicitly | prefill vs decode as separate costs | 10 |
| No-cache arithmetic exact | 710 pinned (40; 100+60; 400+30) | 15 |
| Cached arithmetic exact | 130 = new-only | 10 |
| Decode-equal accounting | no fake 3×; 2.1× with the reason | 15 |
| Billing line connected | cached-prefix pricing; X.4 lineage | 10 |

**60/60**: the finance answer is 710→130 per conversation and 2.1×
(and growing); the screen's trap is counting decode twice to invent
a bigger win — the honest ratio is the stronger answer.
