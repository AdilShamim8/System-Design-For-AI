# Lab d1 — The Ring-Sharded Store: Consistent Hashing, From Scratch

| | |
|---|---|
| **Prerequisites** | Chapters D.0, D.1 (replication, consistent hashing) · Lab x3 helpful |
| **You will build** | `distkv` — a ring-sharded, replicated key-value store with virtual nodes, quorum reads/writes, and a crash-recovery drill — no network, all arithmetic |
| **Est. time** | 3 hours |
| **Cost** | $0 (fully offline, deterministic) |
| **Dataset** | Synthetic keys (built in); no download |

**The story.** Every "we scaled to N nodes" story in a system-design interview ends with the same two questions: *which node owns this key?* and *what happens when you add one?* Modulo hashing answers both badly. In this lab you build the answer that production systems actually run — a consistent-hash ring with virtual nodes — and then you **measure** the claim instead of reciting it: one node added, ~1/N of the keys move. Then you break it: crash a replica, watch quorums refuse to lie, and watch a hot key set one machine on fire (statistically).

The module `labs/code/distkv/run.py` is the reference implementation (~250 lines, seeded, tested — `tests/test_distkv.py`). This lab walks you through building it yourself, then the failure drills.

## Part 1 — The ring (45 min)

Start with the naive version and feel it break:

```python
import hashlib, bisect

def h(s):  # stable position on a 2^64 ring
    return int.from_bytes(hashlib.md5(s.encode()).digest()[:8], "big")

class Ring:
    def __init__(self, vnodes=150):
        self.pos = {}      # position -> node
        self.sorted = []
        self.vnodes = vnodes

    def add(self, node):
        for i in range(self.vnodes):          # virtual nodes!
            self.pos[h(f"{node}#v{i}")] = node
        self.sorted = sorted(self.pos)

    def owner(self, key):
        i = bisect.bisect_right(self.sorted, h(key)) % len(self.sorted)
        return self.pos[self.sorted[i]]
```

**Checkpoint 1:** add nodes `n0..n3`, place 400 keys, record each key's owner. Now `add("new")` and count how many keys moved.

- If you built a `% len(nodes)` version first: ~75% moved. Say why (the modulus changed).
- With the ring: **~20%** (1/5, the new node's share). The gap between those numbers is the entire reason consistent hashing exists.

**The checkpoint exercise:** why does `vnodes=1` produce garbage balance? Place 100 keys on a 3-node ring with vnodes=1 and compute the spread (max node share / min node share). Now vnodes=150. Write down both spreads — you have just derived why every production ring uses vnodes in the hundreds.

## Part 2 — Replication rides the ring (30 min)

A key's R replicas go to the next R *distinct* nodes clockwise:

```python
def owners(self, key, replicas):
    i = bisect.bisect_right(self.sorted, h(key))
    out = []
    while len(out) < replicas:
        n = self.pos[self.sorted[i % len(self.sorted)]]
        if n not in out:
            out.append(n)
        i += 1
    return out
```

Give each `Node` a `data: dict[key, (version, value)]` and a `qps_seen` counter (you'll need it in Part 4).

**Checkpoint 2:** verify that no two keys you place have overlapping-but-identical owner sets unless they're ring-neighbors. Convince yourself with the diagram: replicas = "next doors clockwise."

## Part 3 — Quorums: the arithmetic resists failure (45 min)

Implement `put` (ack when W live replicas hold the newest version) and `get` (consult R holders, take the newest, **read-repair** the laggards — a real store does this on every read):

```python
def put(self, key, value):
    live = [n for n in self._live_owners(key)]
    if len(live) < self.W:
        return False                     # refuse; do NOT half-ack
    version = max((n.data[key][0] for n in live if key in n.data), default=-1) + 1
    for n in live:
        n.data[key] = (version, value)
    return True
```

**Checkpoint 3 — the crash drills (the lab's core):**

1. N=5, replicas=3, W=2, R=2. Write a key; crash ONE member of its replica set. `put` again → acked. `get` → fresh. Why? (2 live ≥ W; the read group overlaps the write group.)
2. Crash a SECOND member. `put` → **False**. This is the store *refusing* rather than risking split brain — the correct behavior, and the one interviewers probe ("your store chose unavailability over potential data loss; defend it").
3. Restart the first crashed node *without* catch-up (it's stale). A quorum read must still return the fresh value AND repair the laggard. Check `data` on the restarted node after the read — that's anti-entropy by read-repair.

**The measured claim** (write it down for your STAR bank): with 400 keys, 5 nodes, vnodes=150, adding one node moved **109/400 = 27%** `[measured: this run, see artifact]` — near the 1/5 = 20% theoretical minimum, versus ~75% for modulo. Your number will differ slightly; the *order of magnitude* is the finding.

## Part 4 — The celebrity partition (30 min)

Add a `qps_seen` counter to `get`: only the nodes that actually serve each read increment. Now:

- Put `tenant:881`, read it 100×.
- Put 30 ordinary keys, read each once.

Print the per-node load. The hot key's two replica members carry ~everything; four nodes idle. **Storage even, load not** — D.1's celebrity partition, measured.

**The mitigation exercise:** implement salting — `tenant:881` becomes `tenant:881:{0..3}`. Reads now scatter-gather 4 keys and merge. Measure: the hot load drops ~4×; read latency becomes the slowest of 4 lookups. That's the trade in one number each way.

## Part 5 — The election drill (30 min, stretch)

Extend with the `Elector` from the reference module: term-based votes, one leader per term. The drill:

1. Three nodes at term 5. Trigger an election on `b` → term 6, `b` wins (majority 2/3).
2. Partition `a` away; `a` still believes term 5. `a` tries to commit → **rejected by term arithmetic** (the rejection is in `stale_leader_writes`).
3. Reconnect `a`; it sees term 6 and steps down.

This is D.3's core sequence, minus log replication (the chapter's stretch exercise: add a `Log` per node and `AppendEntries` heartbeats — see the reference module's `Elector` docstring for the invariants to assert).

## What you must be able to say afterward

1. "Adding a node to my ring moves ~1/N of keys; I measured __%."
2. "My store runs N=5, replicas=3, W=2, R=2: writes survive one replica loss and reads are fresh after ack; two losses refuse writes — availability traded against split brain, deliberately."
3. "My hottest key is __, its replica set carries __× the load of the median node, and the pre-agreed mitigation is salting to __ sub-keys with a __-way read fan-out."

## Failure injection checklist

- [ ] kill 1 replica member → quorum still acks
- [ ] kill 2 → writes refuse (and you can defend why)
- [ ] restart stale → quorum read repairs it
- [ ] hot key → load skew visible; salt → skew drops, fan-out rises
- [ ] old leader after election → term rejection

## System-design question (the point of the lab)

Your vector database vendor says: "sharded by document ID, 3 replicas, majority quorum writes." A customer asks: "when I add a shard, do you re-embed my corpus?" Sketch the answer using today's numbers — and identify what the vendor's answer implies about their ring (or their lack of one).

---

**SOLUTION:** `labs/code/distkv/run.py` + `tests/test_distkv.py` (7 tests) — read it after your own attempt, not before.
