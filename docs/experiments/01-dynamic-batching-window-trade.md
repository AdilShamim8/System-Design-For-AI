# Experiment 01 — Dynamic batching: the window knob's throughput/latency trade

**Format:** research question · hypothesis · environment · configuration ·
baseline · metrics · sample size · results · limitations · reproduction.
This experiment sheet follows the repo's evidence contract
(`docs/STYLING.md`): every number below is `[measured]` from the seeded
simulation; every model assumption is named.

## Research question

Does dynamic (window-capped) dispatch hold static batching's throughput
gain at a fraction of its latency cost, on a heterogeneous-load serving
queue?

## Hypothesis

Yes: the throughput gain comes from the parallelism effect (batch cost
nearly flat to 8 items), which partial fills still capture; the
latency cost comes from straggler wait, which the window caps directly.
So the window knob should trade a little throughput headroom for a lot
of mean latency.

## Environment

- `labs/code/dynamic_batching` (seed 20261223), discrete-event queue
  simulation, stdlib only, <1s on laptop CPU.
- Cost model (STATED, not a hardware claim): per-batch overhead 0.4
  ticks + work flat to 8-way parallelism, then linear.
- This is a **simulation**, not an inference-server benchmark.

## Configuration

300 ticks; Bernoulli(0.6) single-item arrivals (arrival rate strictly
below unbatched service rate); batch size cap 8; dynamic window W = 3.

## Baseline

Unbatched (batch = 1): throughput 0.500 requests/tick, mean latency
34.36 ticks, p95 67.

## Metrics

Throughput (completed/tick), mean end-to-end latency, p95 latency, mean
batch fill. p99 omitted — 300 samples per policy do not support a
meaningful p99 read (the brief's rule: report only what the sample
size supports).

## Sample size

300 arrivals per policy; one seeded run each (deterministic — the
double-run test asserts identity).

## Results — [measured]

| Policy | Throughput/tick | Mean latency | p95 | Mean fill |
|---|---:|---:|---:|---:|
| unbatched | 0.500 | 34.36 | 67 | 1.0 |
| static (B=8) | 0.608 | 6.88 | 14 | 7.96 |
| dynamic (W=3) | 0.608 | **2.73** | **4** | 2.77 |

Hypothesis supported, with a sharper result than predicted: dynamic
kept static's throughput *exactly* (0.608 = 0.608) while cutting mean
latency to 40% of static's (2.73 vs 6.88) — at this arrival rate the
partial fills lose no throughput at all, only parallelism *headroom*
(unused capacity), which does not show in latency until saturation.

## Limitations

- The cost curve is a stated model; real accelerators differ in both
  the flat region and the overhead term.
- Light-load regime (arrival rate < service rate): under saturation
  the fill-vs-throughput coupling would reappear — that regime is lab
  x3's story, deliberately not this one.
- Single seed; determinism makes repetition identical, so variance
  across seeds (not runs) is the unexplored axis.

## Reproduction

```bash
python -m labs.code.dynamic_batching.run   # prints + writes
python -m pytest tests/test_dynamic_batching.py -q
```

Artifact: `docs/audit/artifacts/dynamic_batching.json` (git-SHA-tagged).
