---
chapter_id: "D.0"
title: "Three Copies of the Truth: Replication and Quorums"
topic: "How distributed stores keep data alive and (mostly) fresh"
track: distributed
bloom_stage: ["understand", "apply", "analyze", "evaluate"]
est_read_minutes: 22
prerequisites: ["0.3", "0.4"]
teaching_goal: "Explain single-primary and multi-primary replication, derive when a quorum read is guaranteed fresh (R+W>N), and predict the failure modes — stale reads, split brain, write amplification — that each replication choice buys."
primary_diagram: "diagrams/10-replication-quorum.md"
status: stable
last_updated: 2026-12-16
---

# D.0 — Three Copies of the Truth: Replication and Quorums

The storage box in your architecture diagram is a lie. Not an intentional lie — a simplification that becomes a lie the moment someone asks "what happens if that box dies?" Every production storage system keeps **multiple copies of your data on independent machines**, and nearly every classic distributed-systems disaster is a story about those copies disagreeing.

This chapter is the Layer-1 foundation the rest of Track D stands on. Everything here runs on the same pattern the course has used since Module 0: **what's the simplest thing that works, where does it break at scale, and what trade-off does the fix introduce?**

*(Concept lineage: replication and quorums are covered in depth in ch. 6 of* Designing Data-Intensive Applications *(Kleppmann & Riccomini, 2nd ed.) and in the Dynamo paper (DeCandia et al., SOSP 2007, free PDF). We cite them as further reading; the treatment below is our own.)*

## The problem: disks, machines, and networks all fail — independently

In [0.3](../00-start-here/0.3-boxes-arrows-and-what-theyre-telling-you.md) you learned to read a diagram by asking what each box promises. A single database box promises two things at once: **durability** (data survives crashes) and **availability** (the data is reachable). Those are different promises.

- A failed disk breaks durability *for the data on it* — the service may be up, but the bytes are gone.
- A failed network link breaks availability *for some users* — the bytes are fine, but a third of your traffic can't reach them.

Statistically these failures multiply. If one machine has a 1-in-1000 chance of dying on a given day, a fleet of 1,000 machines should expect **one death per day** — an industry rule of thumb popularized by Google's Jeff Dean (numbers tagged `[heuristic]` throughout this chapter; the failure math itself is arithmetic on assumed rates, not a measurement of your fleet). At fleet scale, "the machine" is always dying. So we copy.

Replication is the answer to a precise question: **how do multiple machines agree to serve the same data when any of them can vanish at any moment, and the network between them can too?**

## Solution 1: The single primary (the one everyone draws)

The simplest design that works:

1. One node is the **primary** (leader). All writes go to it.
2. The primary appends each write to its log and forwards it to N−1 **replicas** (followers).
3. Replicas apply writes in the same order and serve **reads**.

```mermaid
flowchart LR
    W[Client write] --> P[Primary]
    P -->|append to log| P
    P -->|"replicate write #1"| R1[Replica 1]
    P -->|"replicate write #2"| R2[Replica 2]
    R1 -->|serve reads| R1c[Client read]
    R2 -->|serve reads| R2c[Client read]
    P -->|serve reads| Pc[Client read]
```

Why does this design dominate real systems (PostgreSQL, MySQL, MongoDB default, Kafka partitions)? Because **ordering is trivially correct**. There is exactly one node deciding "write A happened before write B," so replicas never disagree about order. Correctness by dictatorship.

**How many replicas do you acknowledge?** Here's the first real decision. The primary can:

- **Acknowledge after writing only its own disk** (async replication): fast, but if the primary dies before replicas catch up, the acknowledged write is gone. You told the client "yes" and then lost the data — the worst possible failure in a storage system.
- **Acknowledge after all N nodes confirm** (sync everywhere): safe, but now your write latency includes the *slowest* replica. One slow machine in another availability zone adds 50–200 ms `[heuristic]` to every write, and one dead replica stops writes entirely.

Both are wrong for production. Production picks the middle.

## Quorums: the arithmetic of overlapping majorities

A **quorum** is "enough nodes that two groups of that size must overlap." With N = 3 replicas, any group of 2 shares at least one node with any other group of 2 — you can't pick 2 nodes and then 2 *different* nodes from a pool of 3.

That overlap is the entire trick:

- **W = 2**: the primary acknowledges a write once any 2 of the 3 nodes have it.
- **R = 2**: a read consults any 2 nodes and takes the newest value.

If **R + W > N**, the read group and the write group must share a node — so at least one node in every read group has seen the newest write. With N=3, R=W=2 gives you 2+2=5 > 3. The client's next read is guaranteed to see the last acknowledged write. This inequality is worth memorizing; it's the answer to half the "why does Cassandra/DynamoDB config look like that" questions in interviews.

```mermaid
flowchart TB
    subgraph N3["N = 3 replicas"]
        A["Node A"]
        B["Node B"]
        C["Node C"]
    end
    W["Write quorum W=2<br/>ack when any 2 store it"] -.-> A & B
    R["Read quorum R=2<br/>read any 2, take newest"] -.-> B & C
    OVERLAP["B is in both groups →<br/>newest write survives"] --> B
```

Common configurations and what they trade:

| Config | Meaning | You get | You pay |
|---|---|---|---|
| R=1, W=1 | any single node | fastest reads and writes | stale reads, lost writes on failover |
| R=1, W=N | write all, read one | fresh reads | a dead replica halts all writes |
| R=N, W=1 | write one, read all | durable writes | a dead replica halts all reads |
| **R=W=(N+1)/2** | majority both ways | consistency that survives ⌊N/2⌋ failures | +1 RTT of latency vs single node |

The majority row is the workhorse: N=3 survives 1 failure, N=5 survives 2. Notice what the table is really saying: **every replication setting is a latency-vs-freshness dial**, and there is no setting that maximizes both. This is the trade-off shape the whole course keeps finding — the same shape as [B.6](../02-genai-system-design/B.6-picking-the-brain-you-can-afford.md)'s fine-tune-vs-RAG fork and [X.4](../04-cross-cutting/X.4-the-bill-nobody-warned-you-about.md)'s cost ladder.

### When a quorum read is still stale

R+W>N guarantees the *last acknowledged* write is visible — eventually, and specifically to reads that complete after it. It does **not** give you:

1. **Read-your-own-writes across a session if the client is load-balanced to different groups while a write is still propagating** — the classic fix is sticky routing or session pinning.
2. **Linearizability when writers overlap.** Two writers acknowledged by different quorums can both believe they won. Dynamo-class stores resolve this with vector clocks or last-write-wins (LWW) — and LWW means **a genuinely newer write can be silently overwritten by an older one whose timestamp skew won**. If that sentence bothers you, good: it's the motivation for [D.3](D.3-the-committee-that-cannot-lie.md), where we make one node per partition the legitimate leader *by election*.
3. **Fresh reads during a failover window.** While a new primary is being chosen, in-flight writes may be rolled back or replayed.

The bridge to the interview layer: the deepest treatment of read-your-writes in this course is Q-BR-9 in [the round-2 bridge bank](../../interview-prep/06-classical-bridge-questions-round2.md), which walks a RAG citation-freshness scenario on top of exactly this arithmetic.

## Failure modes to be able to name

**Split brain.** The network between two halves of the cluster fails. Each half sees the other as dead, and if both elect a new primary, two primaries accept conflicting writes. The single-primary design has no defense of its own; it relies on an external tiebreaker (a third site, a quorum service, or the consensus protocol from D.3) to decide which half may serve writes. A system that lets both halves write is how you lose data *while everything looks green* on dashboards.

**Replication lag.** Async replicas fall behind. Reads from a lagging replica serve yesterday's answer. The mitigations are boring and essential: monitor lag as a first-class metric (replica-lag p99, not just "up/down"), route consistency-sensitive reads to the primary, and add explicit staleness bounds — "serve from replica only if lag < 5 s" `[heuristic]`.

**Write amplification.** Three copies means three disks writing, three networks carrying the payload, and for quorum writes, up to three acknowledgment round trips. Replication is not free durability; it's a 3× (N×) bill on the write path. The same economics show up in [X.4](../04-cross-cutting/X.4-the-bill-nobody-warned-you-about.md) — always ask who pays for the second copy.

**Failover storms.** If the primary pauses (GC, network blip), replicas declare it dead, a new primary is elected, and the old primary — still alive, now demoted — comes back confused. That's the moment durable systems earn their name: the returning ex-primary must discard unreplicated writes or replay them through the new leader. Getting this transition wrong is a documented source of real outages (the "failover caused longer outage than the failure" pattern).

## Where you'll meet this in the AI stack

- **Vector databases.** A RAG index at production scale shards across nodes (that's [D.1](D.1-one-key-three-doors.md)) and replicates each shard; the freshness of "did last night's document re-index make it to my query?" is exactly a quorum/replication-lag question. Case study [09](../../case-studies/09-semi-supervised-platform.md)'s freshness SLO is a replication-lag budget in disguise.
- **Agent state.** C.7's durable agent checkpoints are replicated writes with the same quorum arithmetic — "did my checkpoint land on 2 of 3 storage nodes before the process died?"
- **Feature stores.** A.1's online/offline tables are a replication problem wearing a different hat: the offline (training) copy and online (serving) copy must not diverge silently, or you get training/serving skew — which is drift's evil twin (see [A.1](../01-ml-system-design/A.1-the-recipe-box-everyone-cooks-from.md)).
- **Model registries.** X.0's registry is a small metadata store, but it's usually *the* thing that must never lose a write — teams over-replicate it (N=5) precisely because a lost "promote model X" record is a silent production incident.

## The five questions this chapter should have planted

1. Which box in my diagram is lying about being one machine?
2. When I acknowledge a write, how many disks actually have it? (If you don't know: async replication, and you've accepted data loss on failover.)
3. Do my reads consult a quorum, one node, or the primary? Each is a different freshness/latency point on the dial.
4. What breaks when the network between my replicas fails — and who is the tiebreaker?
5. Who pays for the second and third copy? (Answer: the write path, in latency and money.)

---

**DO** — build it: [Lab d2](../../labs/track-d/lab-d2/README.md) turns this chapter into a running N=3 store with R/W dials you can set, kills replicas, and measures how often stale reads actually occur.

**PERFORM** — say it out loud: "My store runs single-primary with N=3, W=2, R=1. That means acknowledged writes survive one replica loss, and my reads are fast but can lag. My consistency-sensitive endpoint reads with R=2." If you can say that about *your own* system, you've got this chapter.

**REVIEW** — the flashcard deck [Distributed Systems](../../interview-prep/flashcards/11-distributed-systems.md) drills the arithmetic; cheatsheet [16](../../cheatsheets/16-replication-cheatsheet.md) compresses this chapter to one page.
