"""cache_eviction — B.4's eviction policies, measured on one trace.

The caching chapter teaches exact vs semantic caching; the OTHER cache
axis — what to evict when the cache fills — is usually taught as trivia
("LRU is what Redis does"). This module makes the eviction choice
measurable on a trace with the three access patterns that separate the
policies:

  uniform      — no locality: all policies converge, nothing to exploit
  temporal     — hot items revisited (the LRU sweet spot)
  scan         — one pass over cold items (LRU's poison: the flood
                 evicts the hot set; FIFO too; an admission-guarded LRU
                 survives)

Policies implemented: FIFO, LRU, LFU, and LRU + admission guard
("tinyLFU-style" admission sketch: admit on second sight within a
window — the standard mitigation, deterministic here).

Deterministic (seeded trace), stdlib only, <1s. Hit-rate results carry
[measured]; the policy names carry no magic.
"""
from __future__ import annotations

import json
import random

SEED = 20261223
CACHE_SIZE = 50
N_KEYS = 500


class FIFO:
    def __init__(self, size: int) -> None:
        self.size, self.q, self.present = size, [], set()

    def access(self, k: str) -> bool:
        if k in self.present:
            return True
        if len(self.q) >= self.size:
            old = self.q.pop(0)
            self.present.discard(old)
        self.q.append(k)
        self.present.add(k)
        return False


class LRU:
    def __init__(self, size: int) -> None:
        self.size, self.q, self.present = size, [], set()

    def access(self, k: str) -> bool:
        if k in self.present:
            self.q.remove(k)
            self.q.append(k)  # refresh recency
            return True
        if len(self.q) >= self.size:
            old = self.q.pop(0)
            self.present.discard(old)
        self.q.append(k)
        self.present.add(k)
        return False


class LFU:
    def __init__(self, size: int) -> None:
        self.size, self.freq, self.q, self.present = size, {}, [], set()

    def access(self, k: str) -> bool:
        hit = k in self.present
        self.freq[k] = self.freq.get(k, 0) + 1
        if hit:
            return True
        if len(self.q) >= self.size:
            victim = min(self.q, key=lambda x: self.freq[x])
            self.q.remove(victim)
            self.present.discard(victim)
            del self.freq[victim]
        self.q.append(k)
        self.present.add(k)
        return False


class GuardedLRU:
    """LRU + admission: a key must be seen TWICE within its window
    before it earns a slot. Deterministic second-sight rule."""

    def __init__(self, size: int) -> None:
        self.size, self.q, self.present = size, [], set()
        self.seen_once: dict[str, int] = {}
        self.clock = 0

    def access(self, k: str) -> bool:
        self.clock += 1
        if k in self.present:
            self.q.remove(k)
            self.q.append(k)
            return True
        # admission check: seen before, recently?
        if k in self.seen_once and self.clock - self.seen_once[k] <= 64:
            if len(self.q) >= self.size:
                old = self.q.pop(0)
                self.present.discard(old)
            self.q.append(k)
            self.present.add(k)
            del self.seen_once[k]
            return False
        self.seen_once[k] = self.clock  # first sight: don't admit yet
        return False


def trace_uniform(rng: random.Random, n: int) -> list[str]:
    return [f"k{rng.randrange(N_KEYS)}" for _ in range(n)]


def trace_temporal(rng: random.Random, n: int) -> list[str]:
    """A stable hot set (40 keys = 0.8 of accesses) + background noise."""
    hot = [f"hot{i}" for i in range(40)]
    out = []
    for _ in range(n):
        if rng.random() < 0.8:
            out.append(hot[rng.randrange(len(hot))])
        else:
            out.append(f"k{rng.randrange(N_KEYS)}")
    return out


def trace_scan(rng: random.Random, n: int) -> list[str]:
    """Scan resistance, the classic experiment shape: a wall of 80
    distinct cold keys sweeps through, with the 40-key hot set probed
    every 10th access so hits are possible at all. Plain LRU admits
    the sweep and loses the hot set (recency says the wall IS the most
    recent thing); the admission guard refuses most of the wall and
    keeps the hot set. This is the trace that separates recency
    policies from frequency/admission policies — the README says the
    scan shape is the point, not the exact numbers."""
    hot = [f"hot{i}" for i in range(40)]
    out: list[str] = []
    while len(out) < n:
        for s in range(80):  # the wall
            out.append(f"cold{s}")
            if s % 10 == 9:  # probe during, not after
                out.append(hot[rng.randrange(40)])
    return out[:n]


def run() -> dict:
    rng = random.Random(SEED)
    traces = {
        "uniform": trace_uniform(rng, 4000),
        "temporal": trace_temporal(rng, 4000),
        "scan_interleaved": trace_scan(rng, 4000),
    }
    policies = {"fifo": FIFO, "lru": LRU, "lfu": LFU, "lru_guarded": GuardedLRU}
    table = []
    for tname, trace in traces.items():
        for pname, P in policies.items():
            cache = P(CACHE_SIZE)
            hits = sum(cache.access(k) for k in trace)
            table.append({"trace": tname, "policy": pname,
                          "hits": hits, "of": len(trace),
                          "hit_rate": round(hits / len(trace), 4)})
    return {
        "seed": SEED,
        "cache_size": CACHE_SIZE,
        "key_space": N_KEYS,
        "table": table,
        "note": "[measured] seeded traces (uniform/temporal/scan-interleaved), deterministic policies; hit rates are the dependent variable",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.cache_eviction", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
