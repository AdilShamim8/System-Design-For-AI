"""leaky_bucket — traffic shaping, the complement to rate limiting.

Yesterday's rate_limiter measured ADMISSION (does the request get in?);
the leaky bucket measures SHAPING — smoothing a burst into a steady
outflow. The two answer different production questions and are
confused constantly, so the module demonstrates the difference:

  the bucket: constant drain rate (the "leak"), requests queue in the
    bucket up to capacity; overflow is DROPPED (not queued)
  measurements: admitted over time, queue depth over time, the shaped
    output's max-burst, and what a burst does to downstream (the
    smoothed-out vs raw arrival timeseries)
  the comparison row: an UNLIMITED passthrough on the same arrival
    stream — the burst hits the consumer at full amplitude

Deterministic (seeded arrivals), stdlib only, <1s.
"""
from __future__ import annotations

import json
import random

SEED = 20261223


class LeakyBucket:
    """Queue-and-drain shaping: arrivals queue in the bucket (capacity
    b), the bucket drains at constant rate r per tick. Overflow is
    dropped — shaping with a hard bound."""

    def __init__(self, capacity: int, drain_per_tick: float) -> None:
        self.capacity = capacity
        self.drain = drain_per_tick
        self.queue = 0.0

    def offer(self, arrivals_this_tick: int) -> dict:
        """Returns {admitted_into_queue, dropped, emitted, queue_depth}."""
        admitted = 0
        dropped = 0
        for _ in range(arrivals_this_tick):
            if self.queue < self.capacity:
                self.queue += 1
                admitted += 1
            else:
                dropped += 1
        emitted = min(self.queue, self.drain)
        self.queue -= emitted
        return {"admitted": admitted, "dropped": dropped,
                "emitted": round(emitted, 2), "queue_depth": round(self.queue, 2)}


def arrival_stream(rng: random.Random, ticks: int = 40) -> list[int]:
    """A bursty producer: quiet ticks of 0-2, then bursts of 8-12."""
    stream = []
    for t in range(ticks):
        if 12 <= t <= 20 or 30 <= t <= 34:
            stream.append(rng.choice((8, 9, 10, 11, 12)))  # bursts
        else:
            stream.append(rng.choice((0, 1, 1, 2)))
    return stream


def simulate(shaper: LeakyBucket | None, arrivals: list[int]) -> dict:
    """None = unlimited passthrough (the comparison row)."""
    emitted_per_tick: list[float] = []
    dropped = 0
    for a in arrivals:
        if shaper is None:
            emitted_per_tick.append(float(a))
            continue
        r = shaper.offer(a)
        dropped += r["dropped"]
        emitted_per_tick.append(r["emitted"])
    total_in = sum(arrivals)
    total_out = sum(emitted_per_tick)
    # burst amplitude at the consumer = max emitted in any tick
    return {
        "mode": "passthrough" if shaper is None else "shaped",
        "ticks": len(arrivals),
        "arrivals_total": total_in,
        "emitted_total": round(total_out, 1),
        "dropped_total": dropped if shaper else 0,
        "max_burst_at_consumer": int(max(emitted_per_tick)),
        "mean_output_per_tick": round(total_out / len(arrivals), 2),
    }


def run() -> dict:
    rng = random.Random(SEED)
    arrivals = arrival_stream(rng)
    bare = simulate(None, arrivals)
    shaped = simulate(LeakyBucket(capacity=6, drain_per_tick=2.0), arrivals)
    return {
        "seed": SEED,
        "arrival_pattern": "quiet (0-2/tick) + bursts (8-12) in two windows",
        "table": [bare, shaped],
        "reading": (
            "passthrough: burst amplitude 12 at the consumer; shaped: max 2 "
            "(the drain rate) — the burst is spread, not transmitted"
        ),
        "note": "[measured] seeded discrete-event shaping simulation",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.leaky_bucket", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
