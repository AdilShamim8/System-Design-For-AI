---
chapter_id: "D.3"
title: "The Committee That Cannot Lie: Consensus and Raft"
topic: "Electing one legitimate leader when any member can fail or lie about who's alive"
track: distributed
bloom_stage: ["understand", "apply", "analyze", "evaluate"]
est_read_minutes: 24
prerequisites: ["D.0", "D.1"]
teaching_goal: "Explain why split brain cannot be solved by heartbeats alone, walk a full Raft election and log-replication cycle using its real terms (term, election timeout, log matching), and identify which production systems quietly run consensus under your feet."
primary_diagram: "diagrams/13-raft.md"
status: stable
last_updated: 2026-12-16
---

# D.3 — The Committee That Cannot Lie: Consensus and Raft

[D.0](D.0-three-copies-of-the-truth.md) ended on an uncomfortable sentence: quorum reads give you freshness, but two overlapping writers can both believe they won, and a single-primary store has no defense of its own against split brain — it *borrows* one. This chapter is the defense it borrows: **consensus** — getting a set of failure-prone machines to agree on exactly one value (or one leader) even when the network between them is flaky and each member's view of "who's alive" is wrong.

*(Concept lineage: ch. 10 of* Designing Data-Intensive Applications *(2nd ed.) frames consensus; the Raft paper — Ongaro & Ousterhout, "In Search of an Understandable Consensus Algorithm," free PDF at raft.github.io — is the free primary source, and we use its real terms throughout. Our examples and diagrams are original.)*

## Why heartbeats can't fix split brain

The obvious anti-split-brain mechanism: replicas exchange heartbeats; whoever sees the primary die declares it dead and promotes a replica. The flaw is **asymmetric network views**. Node A can reach B but not C; C can reach B but not A. From C's chair, A is dead — promote C. From B's chair, everyone looks fine. Three nodes, two different stories, both locally reasonable, globally catastrophic: A and C both serve writes. That's split brain — the data-loss scenario from D.0, now with a mechanism you can point at.

The lesson researchers converged on (and the reason the FLP impossibility result exists — consensus with *guaranteed* termination is impossible under arbitrary network delay; Raft's honest answer is "extremely likely to terminate"): you cannot settle "who is alive." You must settle "who has **quorum authority**." Any decision that a majority agreed on survives; any decision made without a majority can be safely discarded. A majority is the smallest group that cannot simultaneously exist twice — two majorities of 3 must overlap (D.0's arithmetic, promoted from a read-freshness trick to the foundation of correctness).

## Raft in one act: the election

Raft (the algorithm under etcd, Consul, CockroachDB, and most modern vector-database control planes) makes every node one of three roles: **follower**, **candidate**, or **leader**. Time is divided into **terms** — numbered epochs, each with at most one leader. The full life cycle:

```mermaid
sequenceDiagram
    participant A as Node A (follower)
    participant B as Node B (candidate)
    participant C as Node C (follower)
    Note over A,C: Term 5. No heartbeat arrives within B's election timeout
    B->>B: election timeout fires (150–300ms random)
    B->>A: RequestVote(term=6, lastLogIndex=…)
    B->>C: RequestVote(term=6, lastLogIndex=…)
    A-->>B: vote granted (term 6 > 5)
    C-->>B: vote granted (term 6 > 5)
    Note over B: majority (2 of 3) → B is leader of term 6
    B->>A: AppendEntries (heartbeats + log entries)
    B->>C: AppendEntries (heartbeats + log entries)
    Note over A,C: followers reset election timers on every heartbeat
```

Step by step:

1. **Election timeout.** Each follower has a randomized timer (150–300 ms is the canonical range `[from the Raft paper]`). No heartbeat from a leader arrives → the follower suspects the leader is gone and becomes a candidate.
2. **The term increments.** The candidate bumps the term (term 5 → 6) and sends `RequestVote` to everyone. The term number is the anti-ambiguity device: any message with a *higher* term immediately wins respect; any message with a *lower* term is rejected. When a node sees a higher term than its own, it immediately becomes a follower of that term — even a deposed leader steps down the moment it learns a newer term exists. Stale dictators lose power by arithmetic, not by argument.
3. **Majority vote.** If a majority grants votes, the candidate is leader — exactly one leader can exist per term (you cannot get a majority twice in the same term). If the vote splits (two candidates, randomized timeouts mean this is rare) or no majority arrives, the term ends leaderless; timers fire again, a new term starts. Nothing was decided in the dead term, so nothing is lost.
4. **Log replication.** Every client write goes to the leader, which appends it to its log and sends `AppendEntries` to followers. Once a majority have the entry, the leader **commits** it and applies it to its state machine; the next heartbeat tells followers to commit too. Commit-on-majority is D.0's W=(N+1)/2 write quorum, now with a *legitimate* leader deciding order.

**The log-matching invariant** is what makes a deposed leader harmless: a leader only accepts a follower's acknowledgment if the follower's log matches the leader's prefix, entry for entry, index for index. A returning ex-leader whose log contains uncommitted entries will find its extra entries **overwritten** by the new leader's `AppendEntries` — the "discard or replay unreplicated writes" rule from D.0, executed mechanically.

## What Raft guarantees — and what it costs

**Guarantees (the ones to quote in an interview):**
- **Election safety:** at most one leader per term.
- **Leader append-only:** a leader never overwrites or deletes its own log entries.
- **Log matching:** if two logs have an entry at the same index and term, the logs are identical up to that index.
- **Committed entries survive:** any entry the leader acknowledged survives every future leadership change, because electing a leader requires a majority, and a majority must include a node holding that committed entry (the overlap argument again — it's everywhere).

**Costs (the ones that explain why not everything runs Raft):**
- **Write amplification by majority.** Every commit is a majority round trip. Your write latency includes the *second* fastest peer, every time.
- **Minimum 3 nodes for any fault tolerance.** N=2 tolerates *zero* failures (a majority of 2 is 2); you need N=3 to survive 1, N=5 to survive 2. Consensus quorums are odd-numbered by design.
- **Leadership flaps hurt.** A leader on a flaky network loses quorum, a new one is elected, the flaky leader returns, steps down, campaigns again… Each transition is safe but each one stalls writes for the election window (~hundreds of ms, plus client-retry latency). Tuning election timeouts to your network's tail (not its median) is the practical fix; this is [0.4](../00-start-here/0.4-networks-apis-and-the-request.md)'s tail-latency lesson in a new costume.
- **It decides order, not truth.** Raft commits *operations*; it doesn't validate them. A buggy leader faithfully replicates the bug to a majority. Consensus makes failure *consistent*, which is exactly why you still need the validation layers from [C.2](../03-agentic-system-design/C.2-the-tools-in-the-toolbox.md).

## Where consensus hides in the AI stack (why you should care)

You rarely *run* Raft; you rent it. But you should know when you're leaning on it:

- **Kubernetes/etcd.** Your inference deployment's scheduling state is a Raft log. A flaky etcd member stalls `kubectl apply` — that's an election window, not "Kubernetes being slow."
- **Kafka's controller and KRaft mode.** Partition leadership (which broker owns which partition — D.1's assignment problem, now with failover) moved from ZooKeeper to Raft (KRaft).
- **Vector database control planes.** Which shard owns which vectors, and who's the current "coordinator" — Milvus/etcd, Vespa/consensus-based cluster state. Your query failing over mid-shard-rebalance is Raft work happening under your query.
- **Lock services for single-flight work.** "Only one indexer may rebuild collection X" is a distributed lock — etcd/Consul leases — and the reason a stale lock holder (network partition + lease expiry) must fence its writes is exactly the deposed-leader problem. Fencing tokens exist because heartbeats lie.
- **The model registry's promote button.** "Model v7 is now production" must be *linearizable* — two engineers clicking promote for different models must serialize — so registry backends sit on consensus stores (or a single primary with the same caveats as D.0).

## The five questions this chapter should have planted

1. In my architecture, which decisions must be made *exactly once* across failure — and which component actually makes them?
2. Who breaks ties in my primary/replica topology — a consensus group, a human-configured tiebreaker, or hope?
3. What's my cluster's fault-tolerance arithmetic (survives ⌊(N−1)/2⌋ failures), and is N odd?
4. When a leader flaps, what does my system do — stall safely, or serve two truths?
5. Where do I hold distributed locks, and do my lock holders carry fencing tokens?

---

**DO** — [lab d1](../../labs/track-d/lab-d1/README.md)'s consensus exercise runs a term-based mini-election with three simulated nodes and a partition you control: you'll watch the minority side refuse writes (the correct behavior!) and the returning ex-leader discard its uncommitted entries.

**RUN** — [`labs/code/leader_election`](../../labs/code/leader_election/README.md) is this chapter's full protocol, runnable: a 5-node seeded cluster where the leader dies mid-run — watch the void (the leaderless interval), the split vote retried at a new term, and the successor elected *because voters refuse stale candidates* (the log-up-to-dateness rule this chapter built from D.0's quorum arithmetic). Stale-candidate wins: 0, pinned by test.

**PERFORM** — Q-DS-5 and Q-DS-6 in the [distributed-systems bank](../../interview-prep/07-distributed-systems-questions.md) ask you to narrate a full election and to explain, to a skeptical interviewer, why "just use heartbeats" is not an answer.

**REVIEW** — flashcards [Distributed Systems](../../interview-prep/flashcards/11-distributed-systems.md) drill the terms: term, election timeout, log matching, commit-on-majority, ⌊(N−1)/2⌋.
