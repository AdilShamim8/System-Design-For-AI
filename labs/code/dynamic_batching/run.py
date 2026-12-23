"""dynamic_batching — the serving throughput/latency trade, measured.

The server module measures a fixed-concurrency SLO table; the batching
question — "does grouping requests raise throughput, and what does it
cost in latency?" — is usually answered as trivia ("yes, GPUs like
batches"). This module measures the actual trade on a queue-and-batch
serving simulation:

  requests arrive at a seeded rate with a batch window (max wait W
    ticks); the 'accelerator' processes batches with a per-batch
    overhead and a per-item cost that SHRINKS with batch size (the
    hardware parallelism effect, linear-then-saturating)
  policies:
    unbatched (batch=1)   — the baseline: every request served alone
    static batching       — always wait for the full batch size B
    dynamic batching      — window W: serve whatever has queued when
                           the window closes (the production behavior)

  measurements per policy: throughput (requests finished per tick),
    mean and p95 end-to-end latency, and the batch-fill distribution.

Deterministic (seeded), stdlib only, <1s. The per-item cost curve is a
STATED model (the parallelism effect, saturating at 8 items), not a
claim about any specific hardware — the module's note says so.
"""
from __future__ import annotations

import json
import random

SEED = 20261223
TICKS = 300


def batch_cost(batch_size: int) -> float:
    """Ticks to process a batch: fixed overhead + per-item cost whose
    per-item share shrinks with size until saturation at 8 (the
    accelerator parallelism model — linear gain to 8, then flat)."""
    if batch_size == 0:
        return 0.0
    parallel = min(batch_size, 8)
    effective_per_item = 1.0 * batch_size / parallel  # <=1.0 for b<=8
    return 0.4 + effective_per_item  # overhead + work


def simulate(policy: str, ticks: int = TICKS, arrivals_rate: float = 0.6,
             batch_size: int = 8, window: int = 3) -> dict:
    rng = random.Random(SEED)
    queue: list[tuple[int, int]] = []  # (request_id, enqueued_tick)
    next_id = 0
    completed: list[int] = []  # end-to-end latencies
    fill_sizes: list[int] = []
    tick = 0
    busy_until = -1.0
    arrivals_this_run = 0

    while tick < ticks or queue:
        # arrivals: a single item with probability arrivals_rate
        # (keep arrival rate BELOW the unbatched service rate: a
        # permanently-overflowing queue is lab x3's story, not this one)
        if tick < ticks:
            if rng.random() < arrivals_rate:
                queue.append((next_id, tick))
                next_id += 1
                arrivals_this_run += 1
        # dispatch
        if tick >= busy_until and queue:
            starved = tick >= ticks  # arrivals ended; don't wait forever
            if policy == "unbatched":
                batch = [queue.pop(0)]
            elif policy == "static":
                if len(queue) >= batch_size or (starved and queue):
                    take = min(len(queue), batch_size)
                    batch = [queue.pop(0) for _ in range(take)]
                else:
                    tick += 1
                    continue
            else:  # dynamic: window closes at window ticks since oldest
                oldest = queue[0][1]
                if len(queue) >= batch_size or tick - oldest >= window or starved:
                    take = min(len(queue), batch_size)
                    batch = [queue.pop(0) for _ in range(take)]
                else:
                    tick += 1
                    continue
            cost = batch_cost(len(batch))
            busy_until = tick + cost
            fill_sizes.append(len(batch))
            for rid, enq in batch:
                completed.append(round(tick + cost) - enq)
        tick += 1
        if tick > 10_000:  # safety valve (never expected on these params)
            break

    if not completed:
        return {"policy": policy, "throughput": 0, "mean_latency": None,
                "p95_latency": None, "fills": fill_sizes}
    s = sorted(completed)
    return {
        "policy": policy,
        "arrivals": arrivals_this_run,
        "completed": len(completed),
        "throughput_per_tick": round(len(completed) / (tick or 1), 3),
        "mean_latency": round(sum(completed) / len(completed), 2),
        "p95_latency": s[int(len(s) * 0.95) - 1],
        "batch_fill_mean": round(sum(fill_sizes) / len(fill_sizes), 2) if fill_sizes else 0,
        "fill_histogram": {str(k): fill_sizes.count(k) for k in sorted(set(fill_sizes))},
    }


def run() -> dict:
    rows = [simulate(p) for p in ("unbatched", "static", "dynamic")]
    return {
        "seed": SEED,
        "cost_model": "per-batch overhead 0.4 + work saturating at 8-way parallelism (stated model, not hardware claim)",
        "table": rows,
        "reading": (
            "batching raises throughput via the parallelism effect; static "
            "pays for it in latency when the batch doesn't fill (waits for "
            "stragglers); dynamic keeps the throughput and caps the wait "
            "at the window — the production default"
        ),
        "note": "[measured] seeded discrete-event serving simulation; cost curve is a stated model",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.dynamic_batching", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
