# dynamic_batching — the serving throughput/latency trade, measured

The server module (labs/code/server) measures a fixed-concurrency SLO
table. The batching question — "does grouping requests raise throughput,
and what does it cost in latency?" — usually gets the trivia answer
("GPUs like batches"). This module runs the trade.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Cost model** | per-batch overhead (0.4 ticks) + work whose per-item share is flat to 8-way parallelism, then linear — the accelerator parallelism effect as a STATED model | a4, B.1 |
| **Unbatched policy** | every request served alone (batch=1) | — |
| **Static batching** | wait for the full 8-item batch before dispatch | a4's batch window |
| **Dynamic batching** | dispatch when either the batch fills OR the wait window closes (the production default) | one-pager 08 |

## Run

```bash
python -m labs.code.dynamic_batching.run
python -m pytest tests/test_dynamic_batching.py -q
```

## Seeded results (2026-12-23, seed 20261223) — [measured]

300 ticks, Bernoulli(0.6) single-item arrivals (arrival rate strictly
below unbatched service rate — an overflowing queue is lab x3's story,
deliberately not this one):

| Policy | Throughput/tick | Mean latency | p95 | Mean batch fill |
|---|---:|---:|---:|---:|
| unbatched | 0.500 | 34.36 | 67 | 1.0 |
| static (B=8) | **0.608** | 6.88 | 14 | 7.96 |
| dynamic (W=3) | **0.608** | **2.73** | **4** | 2.77 |

**The reading.** Batching raises throughput 22% (0.500 → 0.608: the
parallelism effect absorbs up to 8 items at the same processing cost —
1.4 ticks for 1 or for 8). Both batched policies cut latency ~5-12×.
The row that earns the module: **static vs dynamic.** Static waits for
the full batch (fill 7.96) — under light arrivals it pays straggler
wait; dynamic dispatches on the window (fill 2.77) and holds the same
throughput (0.608) at a quarter of static's mean latency (2.73 vs
6.88). The window knob IS the latency budget: dispatch-early trades
batch efficiency (smaller fills lose some parallelism headroom) for
wait — which is why production servers (Triton, TGI) expose it.

The cost curve is a stated model (flat-to-8, linear-after), not a claim
about any hardware — the module's note and tests say so.

## Interview connections

- **a4** (the serving lab): "why does batching help, and when doesn't
  it?" — answer with the fill column, not "GPUs like batches."
- **Q-ML-11** (the serving bank): the throughput-vs-latency table is
  the exhibit; the window knob is the control.
- **B.1** / one-pager 08 (inference optimization): dynamic batching is
  the first entry in that chapter's optimization ladder — now with
  numbers.

## Reproducibility

Seed fixed (20261223), stdlib only, <1s, no network. Results carry
`[measured]` with the simulation as REPRO; the cost model is labeled a
stated model. Artifact in `docs/audit/artifacts/dynamic_batching.json`.
