# Experiment 03 — Cache eviction: scan resistance of the admission guard

**Format:** research question · hypothesis · environment · configuration ·
baseline · metrics · sample size · results · limitations · reproduction.

## Research question

Under a scan workload (a wall of once-touched cold keys sweeping the
cache with the hot set probed throughout), how much of the hot set's
hit rate does an admission guard preserve versus plain LRU — and what
does the guard cost on locality-free traffic?

## Hypothesis

Plain LRU treats the scan wall as "the most recent thing" and evicts
the hot set for it; a second-sight admission rule refuses most of the
wall, preserving hot-set membership. On uniform traffic the guard's
refusal rule should cost a little (some useful admissions refused).

## Environment

- `labs/code/cache_eviction` (seed 20261223), trace-driven policy
  comparison, stdlib only.
- Cache 50 slots, key space 500.
- **Simulation** of a trace workload, not a production cache profile.

## Configuration

Three traces of 4,000 accesses each: uniform (random over 500 keys);
temporal (80% of hits concentrated on a 40-key hot set); scan (80-key
cold wall cycles, hot key probed every 10th access). Policies: FIFO,
LRU, LFU, LRU + second-sight admission guard (window 64).

## Baseline

FIFO (the policy with no information).

## Metrics

Hit rate per (trace, policy); the cross-policy spread within a trace.
No latency numbers: this experiment is about *membership* (what stays
cached), not request time.

## Sample size

4,000 accesses per (trace, policy) cell; deterministic single run.

## Results — [measured]

| Trace | FIFO | LRU | LFU | Guarded LRU |
|---|---:|---:|---:|---:|
| uniform | 0.1008 | 0.1010 | 0.1052 | 0.0945 |
| temporal | 0.5777 | 0.6757 | **0.7947** | 0.7810 |
| scan | 0.0073 | 0.0075 | 0.0295 | **0.0370** |

Scan: the guard holds ~5× plain LRU's hit rate (0.0370 vs 0.0075) —
the wall is refused, the hot set keeps its slots. Uniform: the guard
is the *worst* policy (0.0945 < 0.1010) — the admission layer refuses
some of the few useful admissions a locality-free stream offers: the
hypothesis's predicted cost, measured.

## Limitations

- Trace shapes are constructed to separate the policies; real traces
  mix regimes and the best policy depends on the mix.
- The guard is a deterministic second-sight sketch, not a count-min
  TinyLFU: the real-world guard is approximate and uses frequency,
  which would land between LRU-guard and LFU here.
- Hit rates under 0.05 (scan row) are regime demonstrations, not
  operating points anyone ships.

## Reproduction

```bash
python -m labs.code.cache_eviction.run
python -m pytest tests/test_cache_eviction.py -q
```

Artifact: `docs/audit/artifacts/cache_eviction.json` (git-SHA-tagged).
