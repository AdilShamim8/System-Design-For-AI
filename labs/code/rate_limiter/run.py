"""rate_limiter — the four classic algorithms, measured against one burst.

0.4's foundations and lab x2 reference rate limiting as a primitive; this
module makes the algorithm choice MEASURABLE, because the choice is not
cosmetic:

  fixed window    — cheap, allows 2x burst at window edges (the classic
                    boundary artifact)
  sliding log     — exact, memory grows with request volume
  token bucket    — smooth, permits controlled bursts up to bucket depth
  sliding window (approx) — the log's fairness without its memory cost

The simulation drives one client through a window boundary with a
2-second burst, measures admitted/rejected per algorithm and the
boundary artifact (requests admitted at the edge vs the steady rate),
and reports per-second admission timeseries.

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import json
import random
from collections import defaultdict, deque

SEED = 20261222
RATE = 5  # requests per second allowed
BURST = 10  # client sends 10 instant requests at t=0.95s (straddles window)


class FixedWindow:
    def __init__(self, rate: int) -> None:
        self.rate = rate
        self.window = -1
        self.count = 0

    def allow(self, t: float) -> bool:
        w = int(t)
        if w != self.window:
            self.window, self.count = w, 0
        if self.count < self.rate:
            self.count += 1
            return True
        return False


class SlidingLog:
    def __init__(self, rate: int) -> None:
        self.rate = rate
        self.log: list[float] = []

    def allow(self, t: float) -> bool:
        self.log = [x for x in self.log if t - x < 1.0]
        if len(self.log) < self.rate:
            self.log.append(t)
            return True
        return False


class TokenBucket:
    def __init__(self, rate: int, capacity: int | None = None) -> None:
        self.rate = rate
        self.capacity = capacity if capacity is not None else rate
        self.tokens = float(self.capacity)
        self.last = 0.0

    def allow(self, t: float) -> bool:
        self.tokens = min(self.capacity, self.tokens + (t - self.last) * self.rate)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


class SlidingWindow:
    """Approximated with two windows (the standard two-window scheme)."""

    def __init__(self, rate: int) -> None:
        self.rate = rate
        self.prev = 0
        self.cur = 0
        self.window = -1

    def allow(self, t: float) -> bool:
        w = int(t)
        if w != self.window:
            self.prev, self.cur = (self.cur if w - self.window == 1 else 0), 0
            self.window = w
        weighted = self.prev * (1.0 - (t - w)) + self.cur
        if weighted < self.rate:
            self.cur += 1
            return True
        return False


def simulate(limiter) -> dict:
    """A client bursts 10 requests at t=0.95 (straddling the 1s boundary),
    then sends steadily at 3/s for 4 more seconds."""
    rng = random.Random(SEED)
    times: list[float] = [0.95 + i * 0.01 for i in range(BURST)]
    t = 1.5
    while t < 5.5:
        times.append(t)
        t += 1.0 / 3.0
    admitted = 0
    per_second = defaultdict(int)
    edge_admitted = 0  # admissions in [0.95, 1.05]: the boundary artifact
    for ts in times:
        ok = limiter.allow(ts)
        if ok:
            admitted += 1
            per_second[int(ts)] += 1
            if 0.95 <= ts <= 1.05:
                edge_admitted += 1
    return {
        "algorithm": type(limiter).__name__,
        "requests": len(times),
        "admitted": admitted,
        "rejected": len(times) - admitted,
        "edge_admissions": edge_admitted,
        "max_per_second": max(per_second.values()) if per_second else 0,
    }


def run() -> dict:
    rows = [simulate(m(RATE)) for m in (FixedWindow, SlidingLog, TokenBucket, SlidingWindow)]
    return {
        "seed": SEED,
        "setup": f"rate={RATE}/s; client bursts {BURST} requests at t=0.95 (window edge) then steady 3/s",
        "table": rows,
        "reading": (
            "fixed window admits the burst's straddlers twice-over (2x-rate edge); "
            "sliding log rejects exactly; token bucket admits up to capacity then "
            "refills; sliding window approximates the log's fairness"
        ),
        "note": "[measured] seeded discrete-event simulation of the four algorithms",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.rate_limiter", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
