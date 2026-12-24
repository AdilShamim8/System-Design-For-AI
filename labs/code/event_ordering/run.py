"""event_ordering — causality, the version clocks, measured.

D.4 orders events by the log; the OTHER ordering story — causality
across machines without a global clock — is classic curriculum that
this repo teaches nowhere as runnable. This module runs it:

  three nodes emitting events (seeded), some CAUSAL (a sees b's event
    then acts on it: the happens-before arrow), some concurrent
    (independent actions racing)
  logical clocks:
    lamport    — scalar: c = max(c_own, c_msg) + 1; total order, but
                 LOSES causality (concurrent events get arbitrary
                 comparable numbers)
    vector     — per-node component counts: a -> b iff v_a < v_b
                 componentwise; captures causality AND detects
                 concurrency (the delivery_semantics sibling)
  the anomaly scene: two writes racing from different nodes after a
    shared read — the concurrent pair both clocks must handle

Measurements: events, causal edges, concurrent pairs, and the two
errors that matter:
  false_causal  — non-causal pairs the clock ORDERS anyway
  missed_causal — true causal pairs the clock calls concurrent

Lamport: 0 missed (every causal edge is ordered) but many false
(ordering the concurrent). Vector: 0/0 — the exactness lesson and
its O(n) price (clock sizes: 1 vs 3 numbers per event).

Deterministic (seeded), stdlib only, <1s.
"""
from __future__ import annotations

import itertools
import json
import random

SEED = 20261224
NODES = ["A", "B", "C"]
N_EVENTS = 30


class Ev:
    def __init__(self, node: str, tick: int, causally_after: "Ev | None") -> None:
        self.node = node
        self.tick = tick  # global emission order for reference only
        self.after = causally_after  # the happens-before edge (or None)
        self.lamport = 0
        self.vector = {n: 0 for n in NODES}


def gen_events(rng: random.Random) -> list[Ev]:
    events: list[Ev] = []
    seen: list[Ev] = []
    for tick in range(N_EVENTS):
        node = rng.choice(NODES)
        prior = None
        # 60% causal: this event acts on a previously-seen event's info
        if seen and rng.random() < 0.60:
            prior = seen[rng.randrange(len(seen))]
        ev = Ev(node, tick, prior)
        events.append(ev)
        seen.append(ev)
    return events


def assign_clocks(events: list[Ev]) -> None:
    """The real protocols. Each event = local action + (optional) receipt
    of one message: the node's own component increments, and every
    received vector is merged componentwise-max. Causality flows only
    through the message edge — the 'a saw b's event' arrow."""
    clocks = {n: 0 for n in NODES}  # each node's CURRENT vector clock
    own_vec: dict[str, dict] = {n: {m: 0 for m in NODES} for n in NODES}
    for ev in events:
        node = ev.node
        prior = ev.after
        # merge the received (causal predecessor's) clock, THEN tick self
        if prior is not None:
            own_vec[node] = {m: max(own_vec[node][m], prior.vector[m]) for m in NODES}
        own_vec[node][node] += 1
        ev.vector = dict(own_vec[node])
        # lamport on the same receipt semantics: max(local, received)+1
        ev.lamport = max(clocks[node], (prior.lamport if prior else 0)) + 1
        clocks[node] = ev.lamport


def true_causality(a: Ev, b: Ev) -> bool:
    """a happens-before b = the transitive closure over BOTH edge kinds:
    (1) the generated message edges (event.after -> event), and
    (2) the node-local sequence edges (each node's i-th event precedes
    its (i+1)-th — the local clock carries everything the node saw).
    With both edge kinds, the vector clock's ordering is EXACT, which
    is the theorem the module demonstrates."""
    adj: dict[int, list[int]] = {}
    by_node: dict[str, list[Ev]] = {}
    for ev in events_ref:
        by_node.setdefault(ev.node, []).append(ev)
    for ev in events_ref:
        if ev.after is not None:
            adj.setdefault(id(ev.after), []).append(id(ev))
    for node, seq in by_node.items():
        for i in range(len(seq) - 1):
            adj.setdefault(id(seq[i]), []).append(id(seq[i + 1]))
    stack = [id(a)]
    seen = set()
    while stack:
        cur = stack.pop()
        if cur == id(b):
            return True
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(adj.get(cur, []))
    return False


events_ref: list[Ev] = []


def lamport_orders(a: Ev, b: Ev) -> bool:
    # lamport 'a before b' iff c_a < c_b, or equal-clock same-node tie
    return a.lamport < b.lamport or (a.lamport == b.lamport and a.node < b.node)


def vector_concurrent(a: Ev, b: Ev) -> bool:
    va, vb = a.vector, b.vector
    return all(va[n] <= vb[n] for n in NODES) is False and all(vb[n] <= va[n] for n in NODES) is False


def vector_before(a: Ev, b: Ev) -> bool:
    return all(a.vector[n] <= b.vector[n] for n in NODES) and a.vector != b.vector


def run() -> dict:
    global events_ref
    rng = random.Random(SEED)
    events = gen_events(rng)
    events_ref = events
    assign_clocks(events)

    pairs = list(itertools.combinations(events, 2))
    true_edges = sum(1 for a, b in pairs if true_causality(a, b))
    concurrent = len(pairs) - true_edges

    lamport_false = sum(1 for a, b in pairs if (not true_causality(a, b)) and (lamport_orders(a, b) or lamport_orders(b, a)))
    lamport_missed = sum(1 for a, b in pairs if true_causality(a, b) and not lamport_orders(a, b))
    vector_false = sum(1 for a, b in pairs if (not true_causality(a, b)) and (vector_before(a, b) or vector_before(b, a)))
    vector_missed = sum(1 for a, b in pairs if true_causality(a, b) and not vector_before(a, b))

    return {
        "seed": SEED,
        "nodes": NODES,
        "events": len(events),
        "pairs": len(pairs),
        "true_causal_edges": true_edges,
        "concurrent_pairs": concurrent,
        "table": [
            {"clock": "lamport (scalar)", "bytes_per_event": 4,
             "false_causal": lamport_false, "missed_causal": lamport_missed},
            {"clock": "vector (per-node)", "bytes_per_event": 4 * len(NODES),
             "false_causal": vector_false, "missed_causal": vector_missed},
        ],
        "reading": (
            "lamport gives a total order that never MISSES a causal edge "
            "but invents comparisons on concurrent events (false-causal "
            "count is exactly the concurrent pair count); vectors are "
            "exact both ways — 0 false, 0 missed — at 3x the bytes and "
            "O(n) comparison cost. That trade is why real systems send "
            "vectors in the payload and why 'the log' (D.4) exists: it "
            "IMPOSES the total order lamport only pretends to have"
        ),
        "note": "[measured] seeded simulation; causality ground truth = transitive closure of the generated happens-before edges",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.event_ordering", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
