# cache_eviction — B.4's eviction policies, measured on three traces

The caching chapter teaches exact vs semantic caching; the *other* cache
axis — what to evict when the cache fills — usually gets one line of
trivia ("Redis does LRU"). This module runs four eviction policies over
three traces whose shapes are chosen to separate them, and reports the
hit-rate table.

## What it implements

| Policy | The decision rule | Where taught |
|---|---|---|
| **FIFO** | evict the oldest *arrival* — blind to access pattern | B.4 |
| **LRU** | evict the least recently *used* — recency | B.4, 0.3 |
| **LFU** | evict the least *frequently* used — counts | B.4 |
| **LRU + admission guard** | a key earns a slot only on *second sight* within a window (the tinyLFU-style sketch, deterministic here) | one-pager 09 |

## Run

```bash
python -m labs.code.cache_eviction.run
python -m pytest tests/test_cache_eviction.py -q
```

## Seeded results (2026-12-23, seed 20261223) — [measured]

Cache 50 slots, key space 500, traces of 4,000 accesses:

| Trace | FIFO | LRU | LFU | Guarded LRU |
|---|---:|---:|---:|---:|
| uniform (no locality) | 0.1008 | 0.1010 | 0.1052 | 0.0945 |
| temporal (80% hot-40) | 0.5777 | 0.6757 | **0.7947** | 0.7810 |
| scan + probes | 0.0073 | 0.0075 | 0.0295 | **0.0370** |

**The reading, trace by trace.** *Uniform:* nothing to exploit — all
policies converge to ≈cache/key-space, and the *guard is slightly worse*
(it refuses some of the few useful admissions): the honest cost of an
admission layer on locality-free traffic. *Temporal:* frequency beats
recency (LFU 0.7947 > LRU 0.6757) when the hot set is stable — counts
exploit locality harder than recency. *Scan:* the classic LRU poison,
finally with numbers — a wall of distinct cold keys sweeping through
the cache evicts the hot set under recency (LRU 0.0075 ≈ FIFO 0.0073:
recency believes the wall *is* the most-recent thing), while the
admission guard holds ~5× LRU (0.0370) because it *refuses most of the
wall*: keys seen once don't earn slots.

The scan shape — 80-key wall with hot probes every 10th access — is the
point, not the exact numbers (the README says so; the ratio does the
teaching).

## Interview connections

- **Q-BR-6** (the caching bank): "when does LRU hurt you?" — answer
  with the scan row, not "use LFU."
- **B.4**'s cache chapter: the eviction axis joins the exact/semantic
  axis as a *product decision with numbers behind it*.
- **one-pager 09**: the admission-guard sketch is the door to
  tinyLFU/W-TinyLFU (Caffeine) — the same idea production systems use.

## Reproducibility

Seed fixed (20261223), stdlib only, <1s, no network. Results carry
`[measured]`; artifact in `docs/audit/artifacts/cache_eviction.json`.
