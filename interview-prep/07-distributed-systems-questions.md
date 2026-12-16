# Distributed Systems Questions — The Layer-1 Bank

16 questions graded like the real interview. Attempt each with a 5-minute spoken sketch **before** revealing the worked answer. Concept anchors: chapters [D.0](../chapters/06-distributed-systems/D.0-three-copies-of-the-truth.md)–[D.4](../chapters/06-distributed-systems/D.4-the-log-that-never-forgets.md), labs [d1](../labs/track-d/lab-d1/README.md)/[d2](../labs/track-d/lab-d2/README.md), and the classical bridge (bank 06).

---

## Q-DS-1: The 2 a.m. replica loss

Your store: single primary, N=3 replicas, W=2, R=2. At 2 a.m. one replica dies. Walk me through the next write, the next read, and the dashboard that proves both worked. Then tell me what breaks at 4 a.m. when a second one dies.

**Answer (the shape):** Next write: primary + 1 survivor = 2 ≥ W → acked; the dead member is just out of the group. Next read: R=2 from the two live holders; overlap with the write quorum holds → fresh. Dashboard: replica count 2/3 green, write ack latency flat, `unavailable_writes` = 0. At 4 a.m.: one live holder remains; W=2 unreachable → writes **refuse** (correct: availability sacrificed rather than ack a write that a failover might lose); reads still work if data survives on ≥2... no — R=2 also unreachable for keys whose replica set lost both → reads refuse too. The system is down *by design*; the alternative (accept W=1) is split-brain risk. Say that out loud and you've passed.

---

## Q-DS-2: Why not just heartbeats?

An interviewer suggests: "Skip the consensus stuff — replicas exchange heartbeats; if the primary dies, promote the most-caught-up replica." Give the failure scenario that sinks it, in one diagram drawn out loud.

**Answer (the shape):** Asymmetric partition: A↔B fine, B↔C fine, A↔C severed. From C's chair A is dead → C promotes. From B's chair everyone's alive → no promotion. Two primaries, one truth, both "locally reasonable." Heartbeats measure *reachability from one vantage point*, and split brain is precisely two vantage points disagreeing. Majority quorum fixes it because two majorities mathematically overlap — a majority cannot exist twice. (Anchor: D.3's opening; the Raft election drill in lab d1.)

---

## Q-DS-3: The migration that wasn't

You shard by `user_id % 8`. You need 12 shards. Ops says "just add 4 nodes." Estimate what actually happens, and what the right design was.

**Answer (the shape):** `% 8 → % 12` remaps every key where `hash % 8 ≠ hash % 12` — roughly **8/12 ≈ 67–75%** of all data physically moves, while serving traffic. Cache: total miss storm. DB: a migration incident with a freeze window. Right design: consistent hashing with vnodes — one node added moves ~1/N (the arc the newcomer owns), the theoretical minimum, and rebalancing moves bounded slices. Anchor: D.1 + lab d1's measured 27%-vs-75% on 400 keys `[measured: the lab fixture]`.

---

## Q-DS-4: The celebrity tenant

One enterprise tenant generates 60% of your traffic; storage is evenly sharded. The on-call sees one node at 95% CPU, others idle. Give me four mitigations with their costs, in the order you'd apply them.

**Answer (the shape):** (1) **Cache** in front of the shard — cheapest, works because the hot key repeats; cost: stampede on key change. (2) **Salt** the hot key into N sub-keys — 10× capacity on that tenant; cost: reads scatter-gather N partitions and merge. (3) **Move** the hot vnode (needs vnodes; moves a bounded slice); cost: a rebalance op, minutes. (4) **Reject/queue** at the front door (admission control) when saturated anyway; cost: user-visible throttling — the honest last resort. Anchor: D.1 + diagram 11 + the hot-key drill.

---

## Q-DS-5: Narrate a Raft election

Three nodes, leader partitioned away. Walk me through the next 500 ms, using the real terms.

**Answer (the shape):** Followers' randomized election timeouts (150–300 ms) fire — one becomes candidate, bumps term 7→8, sends `RequestVote`. Majority (2/3) grants → leader of term 8, heartbeats flow. Old leader, still on term 7, sends `AppendEntries` → rejected (stale term) → it sees term 8, **steps down immediately**. Its uncommitted entries get overwritten to restore log matching; committed entries survive because any new majority overlaps the old one. The minority side of a partition serving errors is *correct behavior*. Anchor: D.3, diagram 13, lab d1 Part 5.

---

## Q-DS-6: The blocking coordinator

Your 2PC coordinator dies between PREPARE votes and COMMIT. What do the participants do, why is that the *protocol working as designed*, and what's the fix?

**Answer (the shape):** Participants voted YES → each holds prepared state and locks, and may neither commit (decision unknown) nor abort (it might be "commit" — they promised). They block until a coordinator recovers and finishes the protocol from its decision log. That IS 2PC's contract: correctness over availability. Fixes: coordinator log replication + fast recovery; or consensus-based commit (the decision itself is quorum-replicated); or sidestep to a saga when the workflow has external APIs/human steps. Anchor: D.2, diagram 12.

---

## Q-DS-7: Exactly-once, honestly

A vendor claims "exactly-once delivery" in their pipeline product. What's actually true, what did they really build, and what do YOU still owe?

**Answer (the shape):** Exactly-once **delivery** is impossible: the consumer must atomically {process, commit offset} across a crash boundary — no ordering survives. What they built: idempotent producers (broker dedupes by sequence) + transactional consumer offsets (read-offset and output-to-topic commit atomically inside the broker). Exactly-once **effect** inside the log world. You owe: per-stage dedupe (event ID + effect in one local transaction) the moment your effect is external — a DB row, an HTTP call, a bill. Anchor: D.4, lab d2 Part 3's measured duplicate matrix.

---

## Q-DS-8: The freshness budget

RAG support bot: docs upload → chunk → embed → index → query. Users complain "I uploaded it 10 minutes ago and search doesn't see it." Decompose the freshness budget and give me the dashboard.

**Answer (the shape):** Freshness = ingestion lag (upload→chunk event) + embedder consumer lag + index commit + (query-time) read consistency. Dashboard: per-consumer-group lag, end-to-end upload→indexed p95, and the SLO line (e.g., 5 min `[heuristic]`). If read replicas serve the index: replica lag joins the budget. Fix depends on which number is red — a slow embedder is a scaling problem; replica lag is a routing problem (read from primary for freshness-critical queries). Anchor: D.4, diagram 14, case study 09's freshness SLO.

---

## Q-DS-9: Partition key choice

Your event pipeline processes document updates. Someone proposes partitioning by `timestamp`. What breaks, and what's the right key?

**Answer (the shape):** Timestamp keying = **all** current traffic lands in one partition ("today"), older partitions idle; one consumer does everything, the group's parallelism is theater, and order *within* the hot partition is a lie anyway (arrivals aren't sorted). Right key: `document_id` — all events about one doc are ordered (update never overtakes create), and load spreads across partitions. Global ordering across documents doesn't exist in a partitioned log; if a consumer needs it, that consumer is wrong for this substrate. Anchor: D.4's ordering section.

---

## Q-DS-10: R=1 at 3 a.m.

Your latency dashboard shows p99 read latency up 40 ms after you set R=1 to shave latency. Nothing else changed. What did you actually trade, and which endpoint is now lying to users?

**Answer (the shape):** R=1 removed the second-node round trip (the win) but also removed the overlap guarantee: reads can hit a lagging replica → **stale reads with no bound**. The lying endpoint: anything consistency-sensitive — "did my write land?" checks, billing counters, read-your-own-writes flows. The fix isn't R=2 everywhere: pin consistency-sensitive reads (session reads with R=2 or primary), keep R=1 for the tolerant 90%, and monitor replica lag as the safety metric. Anchor: D.0's config table, lab d2's measured matrix.

---

## Q-DS-11: The replay decision

You found a bug in last week's embedding logic. Re-embed or patch forward? What must be true about your pipeline for re-embedding to even be possible?

**Answer (the shape):** Re-embedding needs: a **log** (not a queue) with ≥1 week retention; the raw documents still available (or events carrying the content); a rewindable consumer offset per group; and idempotent writes into the index (dedupe on doc ID, so replay doesn't duplicate). Patch-forward needs: a change-log of affected docs — which you only have if ingestion was logged. The real answer: if you're asking the question *after* discovering the bug, the pipeline either was built on a log or it wasn't; that decision was made months ago. Anchor: D.4 "queues for delegation, logs for truth."

---

## Q-DS-12: Split-brain tiebreaker

You run a primary/replica pair across two AZs with an automatic failover. What breaks at 3 AZ-partition scenarios, and who is allowed to decide "who wins"?

**Answer (the shape):** N=2 has no majority — a tie. Scenario A (AZ1 loses network): the witness/3rd site must break the tie, or both sides promote. Scenario B (primary pauses, not dead): the classic flap — new primary elected, old one returns confused. Scenario C (witness itself unreachable): both sides must *refuse writes* rather than guess. The decider must be a quorum artifact (a 3-node consensus group, a lock service with fencing tokens) — not a human-configured "preferred AZ," which is just a hardcoded guess. This is why production runs N=3 minimum. Anchor: D.3's fencing-token section.

---

## Q-DS-13: The saga compensation that couldn't

Your saga's step 3 is "charge the credit card," and its compensation is "refund." Refunds fail when the payment provider is down. What's the actual state space, and what does the system owe?

**Answer (the shape):** State: charge succeeded, refund pending → user paid, got partial service. The system owes: retry-forever with backoff (money must come back), a dead-letter + human escalation after a threshold, a visible "reversal pending" state, and an audit event. And the design lesson: some effects are **not truly compensable** (an email sent, a token spent) — compensate socially (reversal record, apology credit) and put *that* in the saga's contract. Anchor: D.2's honesty section.

---

## Q-DS-14: Capacity with quorums

Estimate: 50K writes/sec, each 1 KB, N=3, W=2, R=2. How much network and disk does replication add, and what's the write-latency floor?

**Answer (the shape):** Network: every write goes to the primary + replicated to 2 → ~150 KB/sec per write × 3 copies ≈ 3× the naive number: ~150 MB/s aggregate ingress across the cluster (50K × 3KB in flight). Disk: 3× storage + WAL on each. Latency floor: primary disk fsync + fastest-peer round trip (W=2 means the *second* fastest counts); cross-AZ adds the RTT — often the dominant term. The general point: **replication is a 3× bill on the write path**; who pays is a design question. Anchor: D.0's write-amplification section, X.4's cost discipline.

---

## Q-DS-15: The vector DB question

Interviewer: "We shard a 2-billion-vector index across 32 nodes, 3 replicas each, and query with scatter-gather. Walk me through one query's consistency story."

**Answer (the shape):** Query fans out to the shard owners (or their replicas); each returns its top-k; merger takes the global top-k. Consistency: a just-updated vector may be indexed on 2 of 3 replicas of its shard — a query hitting the lagging replica misses it; R=settings decide whether scatter-gather reads a quorum or any replica. Freshness of "did last night's re-embed land" = per-shard replica lag + the ingestion consumer's lag. And hot partitions follow *query topics*, not data size (D.1's LLM-era skew). Anchor: D.1 + B.3 + case study 09.

---

## Q-DS-16: What did you actually build?

Describe a system YOU ran that had replication, sharding, or an event pipeline — and one failure you debugged in it. (No system? Lab d1/d2 IS a system — the honest answer uses it: "I built a ring-sharded store, measured the 1/N remap claim, and ran the quorum crash drills...")

**Answer (the shape):** STAR from the labs: Situation (Layer-1 gap in my own learning), Task (build + measure the claims), Action (ring with vnodes, N=3 quorums, crash matrix — with numbers: 27% moved vs 75% modulo `[measured]`), Result (the interview lines in each lab's "say afterward"). The interviewer is grading whether you've *felt* the trade-offs, not read about them. The labs exist precisely to make this answer true.
