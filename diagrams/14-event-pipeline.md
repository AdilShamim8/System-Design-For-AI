# 14 — The Event-Driven Pipeline: One Log, Many Consumers

*The substrate under D.4 — ingestion as an append-only log with replayable, independent consumers.*

```mermaid
flowchart LR
    subgraph SOURCES["producers (decoupled from consumers)"]
        U[doc upload API]
        CRM[CRM sync job]
        HUM[human approval flow]
    end
    subgraph LOG["append-only log (retention: 7–30 days)<br/>partitioned by document_id"]
        E1["…evt 101"] --- E2["evt 102"] --- E3["evt 103"] --- E4["evt 104…"]
    end
    subgraph CONSUMERS["consumer groups (own offsets)"]
        C1["chunker<br/>offset: current"]
        C2["embedder<br/>offset: current"]
        C3["billing<br/>offset: −5 min"]
        C4["nightly auditor<br/>offset: −12 h"]
    end
    U & CRM -->|"append events"| E4
    HUM -->|"approval events (saga step)"| E4
    E4 --> C1 --> C2 --> IDX[(vector index)]
    E3 --> C3
    E1 --> C4
    C1 -.->|"logic changed? rewind offset<br/>and reprocess"| E1
    IDX --> FRESH["user-visible freshness =<br/>end-to-end consumer lag"]
```

## What the diagram says

**One log, many independent readers.** Producers append facts; every consumer group keeps its own position (offset) and advances at its own pace. The embedder keeps up; billing deliberately lags five minutes to batch; the nightly auditor lags twelve hours by design. Adding the auditor required *zero* producer changes — that decoupling is the architecture's whole value.

**Replay is a rewind.** The embedder's model was upgraded? Rewind its offset to this morning and reprocess. The log is the memory that makes pipelines fixable — a queue (consume-and-delete) cannot do this, which is why "anything you may need to reprocess belongs on a log."

**Freshness is consumer lag.** The user-visible question "did last night's document make it into my search?" is answered by measuring end-to-end lag (upload timestamp → indexed timestamp), the same SLO budget as case study 09. Consumer lag is a first-class monitoring metric — alert on it, don't discover it.

**Partitioning rides the key.** Events about the same `document_id` share a partition, so "update" never overtakes "create." Cross-key order is *not* guaranteed — any logic that assumed global ordering is where the bug lives.

## The failure boundaries to narrate

1. **Consumer crash mid-processing → replay → duplicate effect.** Exactly-once *delivery* is impossible; exactly-once *effect* comes from per-stage dedupe (event ID recorded with the effect in one local transaction) — the drill from D.4.
2. **Schema change on the event:** a renamed field breaks a consumer you forgot existed. Evolve additively; version event types.
3. **Poison event:** one malformed record wedges a consumer group at an offset. Dead-letter queue + skip + alert, or the whole pipeline freezes behind it.
4. **Hot partition:** one `document_id` storm (a tenant bulk-upload) makes one partition's consumer the bottleneck while others idle — D.1's hot-key problem in a pipeline costume.

**Say it in an interview:** "Ingestion is a log, not a queue: every stage is its own consumer group with its own offset, so re-embedding after a model upgrade is an offset rewind, not a re-crawl. Freshness SLO = end-to-end lag, monitored per group. Delivery is at-least-once; each stage dedupes on event ID, so effects are exactly-once."
