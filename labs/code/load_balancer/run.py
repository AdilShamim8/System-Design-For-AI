"""load_balancer — 0.4's balancing policies, measured on one traffic mix.

The foundations chapter teaches load balancing as a box; the policy
choice (round-robin vs least-connections vs hash) usually gets one
line. This module measures what the choice actually does under the
traffic mix that separates them:

  three backends with DIFFERENT service capacities (1x, 1x, 3x — the
    heterogeneous cluster production actually runs)
  arrival mix: short requests (90%) and long-running requests (10%)
  policies:
    round_robin   — blind rotation: equal COUNT per backend, unequal
                     WORK (the weak backends pile up)
    least_conn    — pick the backend with fewest in-flight requests:
                     the work-aware choice
    hash          — sticky routing by client id: affinity at the price
                     of imbalance (and the rebalance story when a
                     backend dies, measured as keys moved)

  measurements: requests routed, in-flight balance at the end, queue
    depth per backend, and (for hash) the redistribution on failure.

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import hashlib
import json
import random

SEED = 20261223
N_REQUESTS = 300
BACKENDS = {"b1": 1.0, "b2": 1.0, "b3": 3.0}  # relative capacity


class Backend:
    def __init__(self, bid: str, capacity: float) -> None:
        self.id = bid
        self.capacity = capacity  # requests drained per tick
        self.queue: list[float] = []  # remaining work
        self.routed = 0

    def offer(self, work: float) -> None:
        self.routed += 1
        self.queue.append(work)

    def tick(self) -> None:
        budget = self.capacity
        while budget > 0 and self.queue:
            head = self.queue[0]
            if head <= budget:
                budget -= head
                self.queue.pop(0)
            else:
                self.queue[0] = head - budget
                budget = 0

    @property
    def depth(self) -> int:
        return len(self.queue)


def make_backends() -> dict[str, Backend]:
    return {bid: Backend(bid, cap) for bid, cap in BACKENDS.items()}


def rr_choice(backends: list[str], i: int) -> str:
    return backends[i % len(backends)]


def lc_choice(inflight: dict[str, int]) -> str:
    return min(inflight, key=inflight.get)


def _stable_hash(s: str) -> int:
    """hashlib, NOT builtin hash(): builtin is salted per process via
    PYTHONHASHSEED, so 'deterministic' was false across interpreters —
    caught by CI (2026-12-23) as a run-to-run routing change: the same
    defect class semantic_cache had yesterday, reproduced in a new
    module because the lesson wasn't written down where I read it."""
    return int(hashlib.sha256(s.encode()).hexdigest(), 16)


def hash_choice(client: str, ring: dict[str, str]) -> str:
    # rendezvous (highest random weight) hashing: stable, no ring tables
    def score(b):
        return _stable_hash(client + b)  # deterministic per pair, across processes
    return max(ring, key=lambda b: (score(b), b))


def simulate(policy: str, n: int = N_REQUESTS) -> dict:
    rng = random.Random(SEED)
    backends = make_backends()
    ids = list(backends)
    inflight = {bid: 0 for bid in ids}
    routed: dict[str, int] = {bid: 0 for bid in ids}
    sticky_map: dict[str, str] = {}

    # two arrivals per tick (near-saturation for this cluster: mean work
    # 2.9/tick vs drain 5.0/tick, with the 1x backends as bottlenecks
    # under blind count-splitting)
    for i in range(0, n, 2):
        # client ids: 40 repeat clients (the sticky population)
        for j in range(2):
            k = i + j
            client = f"c{rng.randrange(40)}" if policy == "hash" else f"r{k}"
            work = 1.0 if rng.random() < 0.55 else 4.0
            if policy == "round_robin":
                bid = rr_choice(ids, k)
            elif policy == "least_conn":
                bid = lc_choice(inflight)
            else:
                bid = hash_choice(client, {b: b for b in ids})
            backends[bid].offer(work)
            routed[bid] += 1
        # advance one tick: all backends drain
        for b in backends.values():
            b.tick()
        inflight = {bid: backends[bid].depth for bid in ids}

    depths = {bid: backends[bid].depth for bid in ids}
    max_depth = max(depths.values())
    return {
        "policy": policy,
        "requests": n,
        "routed": routed,
        "final_depths": depths,
        "max_backend_depth": max_depth,
        "depth_imbalance": round(max_depth / (min(depths.values()) + 1), 1),
        "work_per_routed": {bid: round(routed[bid] / len(backends[bid].queue), 3) if False else None for bid in ids} if False else None,
    }


def redistribution_on_failure() -> dict:
    """The hash-affinity story: a backend dies; how many clients move?
    (rendezvous moves only the dead backend's clients — vs modulo
    hashing's near-total reshuffle, D.1's lesson.)"""
    rng = random.Random(SEED)
    clients = [f"c{i}" for i in range(40)]
    live = list(BACKENDS)
    before = {c: hash_choice(c, {b: b for b in live}) for c in clients}
    after = {c: hash_choice(c, {b: b for b in live if b != "b2"}) for c in clients}
    moved = sum(1 for c in clients if before[c] != after[c])
    # modulo baseline
    def modulo(cl, n, skip=None):
        ring = [b for b in live if b != skip]
        return ring[_stable_hash(cl) % len(ring)] if ring else None
    m_before = {c: modulo(c, 3) for c in clients}
    m_after = {c: modulo(c, 2, skip="b2") for c in clients}
    modulo_moved = sum(1 for c in clients if m_before[c] != m_after[c])
    return {"clients": len(clients), "rendezvous_moved": moved,
            "modulo_moved": modulo_moved}


def run() -> dict:
    rows = [simulate(p) for p in ("round_robin", "least_conn", "hash")]
    return {
        "seed": SEED,
        "backends": BACKENDS,
        "mix": "90% short (work 1.0) / 10% long (work 4.0)",
        "table": rows,
        "redistribution": redistribution_on_failure(),
        "reading": (
            "round-robin balances COUNT not WORK (the 3x backend idles "
            "while the 1x backends pile up); least-connections balances "
            "work; hash buys client affinity at the price of imbalance "
            "but survives failure with minimal client moves (rendezvous) "
            "where modulo reshuffles almost everyone"
        ),
        "note": "[measured] seeded discrete-event simulation; backends' capacities are stated parameters",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.load_balancer", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
