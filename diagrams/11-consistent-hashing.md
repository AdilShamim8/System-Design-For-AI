# 11 — Consistent Hashing: The Ring That Survives Resizes

*The substrate under D.1 — why one node change moves ~1/N of keys, not all of them.*

```mermaid
flowchart TB
    subgraph RING["Hash ring  0 .. 2^64"]
        direction LR
        NA["node A<br/>vnode @ 0.12"]
        NA2["node A<br/>vnode @ 0.47"]
        NB["node B<br/>vnode @ 0.28"]
        NB2["node B<br/>vnode @ 0.66"]
        NC["node C<br/>vnode @ 0.81"]
        NC2["node C<br/>vnode @ 0.05"]
    end
    K1["key 'user:42'<br/>hash = 0.30"] -->|"clockwise to next vnode"| NB2
    K2["key 'doc:9'<br/>hash = 0.52"] -->|"clockwise"| NA2
    K3["key 'vid:7'<br/>hash = 0.90"] -->|"wraps to 0.05"| NC2
    NEW["ADD node D @ 0.50"] -.->|"only keys in (0.47, 0.50] move<br/>≈ 1/N of the ring"| NA2
    HOT["HOT key 'tenant:881'"] ==>|"95% of QPS on one vnode"| NB2
    CACHE["mitigations: salt the key,<br/>move hot vnode, cache, or reject"] -.-> HOT
```

## What the diagram says

**Placement (left):** nodes hash onto the ring not once but *many times* — virtual nodes. A key hashes to a position and belongs to the first vnode clockwise. Node D joins at 0.50 and takes over only the arc between the previous vnode and itself: about `1/N` of the keys, the theoretical minimum for a resize. Compare modulo sharding (`hash % N`), where adding one node remaps nearly every key.

**Why vnodes:** with one position per node, ring arcs are wildly uneven (a 3-node ring can give one node 60% by hash luck). Many small positions average out each node's share — and when a vnode moves, it moves a *small bounded slice*, which is what makes load-aware rebalancing safe.

**The hot partition (bottom):** a fair ring balances *storage*, not *load*. One viral tenant's key lands on one vnode; storage says 1%, traffic says 95%. The four exits: **salt** the key into sub-keys (fan-out on reads), **move** the hot vnode, **cache** in front (until the hot key changes), or **reject/queue** early (the admission ladder from lab x3).

**Replication rides the ring too:** a key's N replicas go to the next N *distinct* nodes clockwise — vnode mixing spreads a dead node's load across the whole cluster instead of dumping it on one neighbor.

## The failure boundaries to narrate

1. **Resize with modulo:** ~N/(N+1) of keys move — the migration bomb.
2. **Ring without vnodes:** one node owns half the ring; "balanced" by average, unbalanced in fact.
3. **Hot key on a cache miss stampede:** the mitigation floods the same vnode it protects.
4. **Topic-skew (LLM era):** vector partitions are even, but queries follow *user intent* — a spike on one broken product hammers that product's embedding shards. Traffic distribution, not data distribution, is the skew that matters.

**Say it in an interview:** "Ring hash, 150 vnodes per node — a resize moves ~1/N of keys, and rebalancing moves bounded slices. Our hottest key is tenant 881; the pre-agreed plan at 10× load is salt-to-16 and accept the read fan-out."
