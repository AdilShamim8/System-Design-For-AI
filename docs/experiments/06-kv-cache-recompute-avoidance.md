# Experiment 06 — KV cache: the cost of not caching prefixes

**Format:** research question · hypothesis · environment · configuration ·
baseline · metrics · sample size · results · limitations · reproduction.

## Hypothesis

Without the KV cache every turn reprocesses the full history, so total
attention work grows ~quadratically with conversation length; with
prefix caching each turn pays only its new tokens against the kept
context (linear growth), so the gap between configs grows every turn.
Decode cost is equal in both configs — the difference is entirely
prefill, which is the accounting trap.

## Research question

What does the KV cache actually save in a short multi-turn
conversation — in prefill tokens and in total attention work — and
what is the honest ratio when decode is accounted correctly?

## Environment

- `labs/code/kv_cache` (deterministic), stdlib only, <1 s.
- **Stated cost model**: per-token attention linear in kept context —
  a model, not a transformer measurement.

## Configuration

6-turn conversation (user 40/60/30 tokens, assistant 120/200/150);
two configs (no cache / cached prefix); attention cost = new×(kept).

## Baseline

No cache (the naive client).

## Metrics

Prefill tokens processed; total attention pairs; work ratio.

## Sample size

One conversation shape, deterministic single run.

## Results — [measured]

| Config | Prefill tokens | Attention pairs |
|---|---:|---:|
| no_cache | **710** | 863,100 |
| cached | 130 | 414,700 |

Ratio: **2.1×** in total work for a 3-turn chat — and the gap grows
with every turn (710 = 40 + 160 + 430 reprocessed vs 130 new). The
hypothesis held: quadratic recompute avoided, decode equal in both,
the honest ratio 2.1× not the 3× of naive double-counting.

## Limitations

One conversation shape; a linear attention model (real attention has
quadratic self-cost within the prompt, which would widen the gap);
no batching/eviction effects (dynamic_batching covers those); the
"cached" config assumes the prefix is resident — cache_eviction
measures when that assumption breaks.

## Reproduction

```bash
python -m labs.code.kv_cache.run
python -m pytest tests/test_kv_cache.py -q
```
