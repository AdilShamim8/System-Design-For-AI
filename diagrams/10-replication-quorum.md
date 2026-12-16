# 10 — Replication & Quorum: One Value, Three Machines

*The substrate under D.0 — how copies stay alive and how quorums make reads fresh.*

```mermaid
flowchart TB
    subgraph CLIENT["Client"]
        W["write(x=7)"]
        R["read(x)"]
    end
    subgraph CLUSTER["N = 3, single primary"]
        P["PRIMARY<br/>log: x=7"]
        F1["REPLICA 1<br/>log: x=6 (catching up)"]
        F2["REPLICA 2<br/>log: x=7"]
    end
    W -->|"1. all writes enter here"| P
    P -->|"2a. replicate (async)"| F1
    P -->|"2b. replicate"| F2
    P -->|"3. ack when quorum W=2<br/>(self + 1 replica)"| W
    R -->|"R=2: ask any two"| P & F2
    P -.->|"lag = replica 1 behind"| F1
```

## What the diagram says

**Write path (top):** every write hits the primary — that's what makes ordering trivially correct. The primary replicates and acknowledges once `W` nodes hold the value. With `W=2` the ack survives one replica loss; with async replication, replica 1 may still hold `x=6` — it is *lagging*, not broken.

**Read path (bottom):** `R=2` means the reader consults any two nodes and takes the newest. Because `R+W=4 > N=3`, the read group must overlap the write group — at least one node in every read has the acknowledged value. That single inequality is the whole freshness guarantee.

## The failure boundaries to narrate

1. **Ack-before-replicate (W=1):** the primary dies before replicating — the acknowledged write vanishes on failover. Data loss, green dashboards.
2. **Stale read (R=1):** the reader hits replica 1 alone and sees `x=6`. Fast, wrong.
3. **Split brain:** the network between primary and both replicas fails; each side sees the other as dead. Nothing in this diagram decides who may serve writes — that's [diagram 13](13-raft.md)'s job.
4. **Lag window:** replica 1 is within its lag budget (say <5 s). Route consistency-sensitive reads to a fresh node or the primary; route everything else to replicas and stay fast.

**Say it in an interview:** "Single primary, N=3, W=2, R=2 — writes survive one failure, reads are fresh after ack, both pay one extra round trip. Freshness-critical endpoints pin to the primary; the rest read replicas with a lag bound."
