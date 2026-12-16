# Flashcards — Distributed Systems (Track D)

20 cards. The Layer-1 arithmetic and one-liners, drilled. Pairs with chapters D.0–D.4 and bank 07.
---

**The quorum inequality, stated once.**

> R + W > N means the read group and the write group must share a node — so every read sees the last acknowledged write. N=3, R=W=2 is the workhorse: 2+2=5>3.

**Why single-primary dominates.**

> Exactly one node decides write order, so replicas never disagree about sequence. Correctness by dictatorship — and its price: every write pays the replication round trip.

**What W=1 async actually promises.**

> "We acked your write" means one disk has it. If the primary dies before replicas catch up, the acked write is gone — the worst failure a storage system can have (Q-DS-1).

**The failover refusal (say it proudly).**

> With 2 of 3 replica members down, W=2 is unreachable — the store REFUSES writes. That's availability sacrificed deliberately rather than risk split brain (Q-DS-10).

**Consistent hashing in one sentence.**

> Nodes and keys hash onto a ring; a key belongs to the first vnode clockwise — so adding a node moves only the arc it takes over, ~1/N of keys, the theoretical minimum.

**Modulo sharding's bomb.**

> hash % N depends on N — change N and ~N/(N+1) of keys remap. A resize becomes a migration incident (Q-DS-3).

**Why virtual nodes exist.**

> One position per node = wild arc imbalance; 150 vnodes per node averages the share AND makes rebalancing move bounded slices (D.1).

**The celebrity partition.**

> Storage is even; traffic isn't. One hot key: 1% of data, 95% of QPS. Mitigations in order: cache, salt, move, reject (Q-DS-4).

**The LLM-era skew.**

> Vector shards are balanced by data; queries follow user intent. A spike on one broken product hammers that product's embedding shards — traffic distribution, not data distribution.

**2PC's blocking window.**

> Coordinator dies between vote and commit → every YES-voter holds locks, can neither commit nor abort, until recovery. Correct but blocking — the protocol working as designed (Q-DS-6).

**The saga trade.**

> No cross-system locks; each step is local; failures trigger compensations in reverse. Price: isolation — observers see partial states, so PENDING/PROCESSING is the honesty mechanism.

**Heartbeats can't fix split brain because...**

> Heartbeats measure reachability from ONE vantage point; split brain IS two vantage points disagreeing. Only a majority quorum fixes it — two majorities must overlap (Q-DS-2).

**Raft terms in one line.**

> Time is numbered epochs; at most one leader per term; any message with a higher term instantly wins; a deposed leader steps down the moment it sees one.

**What commit-on-majority guarantees.**

> A committed entry survives every future election: any new majority overlaps the old one, so someone holding the entry is always in power.

**Why consensus clusters are odd.**

> N=2 tolerates zero failures (majority of 2 is 2); N=3 survives 1, N=5 survives 2 — ⌊(N−1)/2⌋. Even-sized clusters waste a machine.

**Queue vs log.**

> Queues delegate (consume = delete); logs remember (consumers hold offsets; rewind = replay). Anything you may need to reprocess belongs on a log — "queues for delegation, logs for truth."

**Exactly-once, honestly.**

> Exactly-once DELIVERY is impossible (process and offset-commit can't be atomic across a crash). Exactly-once EFFECT is buildable: idempotent producer + transactional offsets + per-stage dedupe on event ID (Q-DS-7).

**The freshness budget.**

> User-visible freshness = ingestion lag + consumer lag + index commit + read consistency. It decomposes; each term has an owner and a dashboard (Q-DS-8).

**Durable execution in one sentence.**

> State is an event log, recovery is replay: intent logged before acting, LLM outputs logged never recomputed, side effects idempotent — a crash costs one step of ambiguity and zero re-execution (C.7).

**The durable-agent ambiguity window.**

> Any (tool_call, result) pair with no result yet = the one step the crash may have half-done. find_pending() names it; the idempotency key makes the retry safe (lab c6).
