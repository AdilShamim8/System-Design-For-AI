"""backpressure — the queue lesson, measured: what shedding actually buys.

X.3's queue chapter and lab x3 teach the reasoning; this module makes the
trade runnable. A producer pushes jobs into a bounded queue; a worker
drains at a fixed rate. Two policies:

  drop-tail (the default)      — the queue fills; NEW arrivals are
                                 rejected outright when full
  load-shed + drop-oldest      — when full, the OLDEST job is evicted
                                 (its wait already invested) to admit the
                                 new one; effectively fresh-work-priority

The simulation measures, per policy, at an arrival burst exceeding
capacity: admitted, completed, dropped-young (never started), dropped-old
(waited then evicted), and end-to-end latency of the completed jobs —
including the queue-drain clock for the stragglers the burst leaves
behind.

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import random
from collections import deque

SEED = 20261222


def simulate(policy: str, capacity: int = 20, worker_rate: int = 4,
             arrivals: int = 80) -> dict:
    """One burst: 80 jobs into a 20-slot queue drained 4/step."""
    rng = random.Random(SEED)
    q: deque[tuple[int, int]] = deque()  # (job_id, enqueued_at)
    next_id = 0
    completed: list[int] = []  # end-to-end waits
    dropped_young = dropped_old = 0
    admitted = 0
    clock = 0

    for step in range(arrivals + 40):  # arrivals + drain time
        # 1. arrival (burst pattern: heavy early)
        if step < arrivals:
            arrives = rng.choice((6, 7, 8, 9, 12))  # bursty: exceeds the 4/step drain
            for _ in range(arrives):
                if len(q) < capacity:
                    q.append((next_id, clock))
                    admitted += 1
                else:
                    if policy == "drop_oldest" and q:
                        _, enq = q.popleft()  # evict the oldest waiter
                        dropped_old += 1
                        q.append((next_id, clock))
                        admitted += 1
                    else:
                        dropped_young += 1
                next_id += 1
        # 2. worker drains
        for _ in range(worker_rate):
            if q:
                job, enq = q.popleft()
                completed.append(clock - enq)
        clock += 1

    return {
        "policy": policy,
        "capacity": capacity,
        "arrivals_issued": arrivals * 2 if False else next_id,
        "admitted": admitted,
        "completed": len(completed),
        "dropped_young": dropped_young,
        "dropped_old": dropped_old,
        "mean_wait": round(sum(completed) / len(completed), 2) if completed else None,
        "p95_wait": sorted(completed)[int(len(completed) * 0.95) - 1] if completed else None,
    }


def run() -> dict:
    tail = simulate("drop_tail")
    shed = simulate("drop_oldest")
    return {
        "seed": SEED,
        "setup": "queue capacity 20, worker drains 4/step, bursty arrivals",
        "table": [tail, shed],
        "reading": (
            "drop-tail rejects arrivals once full (dropped-young = never waited); "
            "drop-oldest evicts invested waiters to admit fresh work — same "
            "completions, different victims. The policy choice is 'whose loss?'"
        ),
        "note": "[measured] seeded discrete-event simulation",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.backpressure", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
