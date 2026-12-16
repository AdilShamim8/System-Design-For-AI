# 13 — Raft Consensus: One Legitimate Leader per Term

*The substrate under D.3 — how a committee of failure-prone machines agrees on exactly one leader.*

```mermaid
sequenceDiagram
    participant A as Node A
    participant B as Node B
    participant C as Node C
    Note over A,C: Term 7 — B is leader, heartbeats flowing
    Note over B: network partition: B ⟷ A,C severed
    A->>A: no heartbeat before election timeout<br/>(150–300 ms, randomized)
    C->>C: same — timeout fires
    A->>B2: …
    A->>C: RequestVote(term=8, lastLog=…)
    C->>A: RequestVote(term=8)
    Note over A,C: votes split or granted —<br/>whoever hits majority 2/2 first wins term 8
    A-->>C: (example: C wins — A grants, C self-votes)
    Note over B: B (old leader) still thinks it leads term 7
    B->>A: stale AppendEntries(term=7)
    A-->>B: REJECT (term 7 < 8)
    Note over B: B sees higher term →<br/>steps down to follower instantly
    Note over A,C: C's AppendEntries(term=8) replicate;<br/>B's uncommitted entries get overwritten<br//>to restore log matching
```

## What the diagram says

**Terms are the anti-ambiguity device.** Time is divided into numbered epochs; each term elects at most one leader. Any message with a higher term instantly wins respect — any message with a lower term is rejected. A deposed leader doesn't argue; it discovers a higher term and steps down. Power changes by arithmetic, not by consensus-about-who's-alive (which is impossible — the asymmetric-network lesson that opens D.3).

**Elections are majority votes.** A follower whose randomized election timeout fires first becomes a candidate, increments the term, and asks for votes. Exactly one candidate can reach a majority in a term — two majorities of 3 must overlap, so two winners in one term is arithmetically impossible. Split votes (two candidates) end the term undecided; timers re-fire; a new term begins. Nothing was decided in the dead term, so nothing is lost.

**Commit-on-majority.** The leader appends client writes to its log and replicates via `AppendEntries`. Once a majority hold an entry, it is committed — and because any *future* majority must overlap this one, committed entries survive every subsequent election. That's D.0's overlap argument promoted from freshness trick to correctness foundation.

**The log-matching invariant** makes the returning ex-leader harmless: logs identical up to any shared (index, term); a recovering node's stray uncommitted entries are overwritten by the legitimate leader. "Discard or replay unreplicated writes" from D.0, executed mechanically.

## The failure boundaries to narrate

1. **Minority partition:** the old leader sits alone with no majority → cannot commit → serves errors. *Correct* behavior, not an outage bug. Say that out loud in interviews.
2. **Leader flap on a flaky network:** each election stalls writes for the election window. Tune timeouts to network *tail*, not median.
3. **N=2 consensus:** a majority of 2 is 2 — tolerates zero failures. Consensus clusters are odd-numbered (3 survives 1, 5 survives 2, ⌊(N−1)/2⌋ generally).
4. **Consensus decides order, not truth:** a buggy leader replicates the bug to a majority with perfect consistency. Validation layers (C.2) still matter.

## Where it hides

etcd/Kubernetes scheduling state, Kafka's controller (KRaft), vector-DB control planes (which shard owns what, who's coordinator), distributed locks with fencing tokens, and the model registry's linearizable "promote" button.

**Say it in an interview:** "Three nodes, randomized 150–300 ms timeouts. A dead-or-partitioned leader triggers a term bump and a majority vote; two winners in one term is impossible because majorities overlap. Commits need a majority, so they survive ⌊(N−1)/2⌋ failures; the deposed leader steps down the moment it sees a higher term."
