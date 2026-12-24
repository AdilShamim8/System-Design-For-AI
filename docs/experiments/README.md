# Experiments — the hypothesis-tested index

The repo's `labs/code/` modules produce measured tables; this directory
is the *experiment layer* on top: the same evidence, written up in the
research format (question / hypothesis / configuration / metrics /
results / limitations / reproduction) so a learner sees how to frame a
measurement, not just read one.

| # | Experiment | Module | The one-line finding |
|---|---|---|---|
| [01](./01-dynamic-batching-window-trade.md) | Dynamic batching's window knob | `dynamic_batching` | dynamic holds static's throughput exactly while cutting mean latency to 40% (0.608/0.608; 2.73 vs 6.88) |
| [02](./02-load-balancer-policy-heterogeneous.md) | Balancer policy on a 1×/1×/3× cluster | `load_balancer` | policy choice alone moves worst-case queue depth 15× (45 → 3) |
| [03](./03-cache-eviction-scan-resistance.md) | Scan resistance of admission guards | `cache_eviction` | guard holds 5× LRU's hit rate under scan and pays a measured penalty on uniform traffic |
- [04 — ANN probe dial: recall/cost frontier](./04-ann-probe-recall-cost-frontier.md)
- [05 — Quantization: cosine vs ranking](./05-quantization-cosine-vs-ranking.md)
- [06 — KV cache: recompute avoidance](./06-kv-cache-recompute-avoidance.md)

**Reading rules** (shared by all sheets): every number is `[measured]`
from the seeded simulation named in the sheet — the module is the
REPRO and its artifact is git-SHA-tagged in `docs/audit/artifacts/`.
Every simulation is a *model* of a system, not a benchmark of one; the
limitations section of each sheet says where its claims stop. p99 is
reported only where sample size supports it (experiment 01's 300
samples do not).
