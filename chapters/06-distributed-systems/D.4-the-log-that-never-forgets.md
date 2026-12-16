---
chapter_id: "D.4"
title: "The Log That Never Forgets: Streams and Exactly-Once"
topic: "Event-driven pipelines, replay, and the hardest guarantee in distributed systems"
track: distributed
bloom_stage: ["understand", "apply", "analyze", "evaluate"]
est_read_minutes: 22
prerequisites: ["D.0"]
teaching_goal: "Distinguish a queue from a log, design an event-driven pipeline around replayability, and explain precisely why exactly-once delivery is impossible but exactly-once *effect* is achievable with idempotency and transactional consumers."
primary_diagram: "diagrams/14-event-pipeline.md"
status: stable
last_updated: 2026-12-16
---

# D.4 — The Log That Never Forgets: Streams and Exactly-Once

Every interesting AI system is secretly a pipeline: documents arrive, get chunked, embedded, indexed, queried, answered, logged, billed. [X.0](../04-cross-cutting/X.0-the-pipes-behind-the-magic.md) named the batch/streaming split at the architecture level. This chapter goes one level down, to the substrate question every such pipeline must answer: **how do stages hand work to each other such that nothing is lost, nothing is done twice, and yesterday's data can be reprocessed when today's logic changes?**

*(Concept lineage: ch. 12 of* Designing Data-Intensive Applications *(2nd ed.); Pat Helland's "Immutability Changes Everything" (CIDR 2015, free PDF); Kafka's exactly-once engineering posts — all cited in our registry. Treatment below is original.)*

## Queue vs. log: the distinction that decides your architecture

A **queue** (RabbitMQ-style, SQS-style) is a to-do list: a consumer takes a message, and the message goes away. Great for delegating work, terrible for history — once consumed, the event is gone. If you discover at 2 p.m. that your embedding model was broken all morning, a queue cannot help you: those documents were "done," wrongly.

A **log** (Kafka-style, Kinesis-style) is a ledger: consumers *read* by position, and the log retains events — hours, days, weeks. Reading doesn't delete anything; each consumer group just remembers its own position (an "offset"). If your embedding model was broken all morning, you rewind the consumer group's offset to 9 a.m. and reprocess. The log is the memory that makes pipelines fixable.

```mermaid
flowchart LR
    subgraph LOG["The append-only log (retention: 7 days)"]
        E1["evt 101"] --- E2["evt 102"] --- E3["evt 103"] --- E4["evt 104"]
    end
    P[producer: doc-ingest] -->|append| E4
    C1[consumer group: embedder<br/>offset=103] -->|read, commit offset| E3
    C2[consumer group: auditor<br/>offset=101] -->|read, commit offset| E1
    C1 -.->|"replay: rewind offset"| E1
```

Two consumer groups read the same events at different positions — the embedder keeps up, the nightly auditor lags by design. That's the second superpower of logs: **multiple independent readers of the same history** (embedding pipeline, billing pipeline, analytics pipeline) without producers knowing any of them exist. Producers append; consumers appear and disappear; nothing couples.

**The rule this course endorses:** *queues for delegation, logs for truth.* Anything you may need to reprocess — ingestion, feature computation, billing events — belongs on a log. Anything fire-and-forget — "email this receipt" — can ride a queue. When in doubt, log; storage is cheaper than regret.

## Event-driven architecture: the pattern, honestly

An **event-driven** system is one where stages communicate by appending facts to a log rather than calling each other. Compare the two shapes for our document-ingestion flow:

- **Request-driven:** upload service → *calls* → chunker → *calls* → embedder → *calls* → indexer. Each call is synchronous coupling: the uploader's latency is the sum of the pipeline; the embedder's outage blocks uploads; adding an auditor means changing the uploader.
- **Event-driven:** uploader appends `DocUploaded`; the chunker, embedder, indexer, and auditor each subscribe independently. The uploader's latency is one append. The embedder's outage buffers in the log (backpressure becomes "consumer lag," a measurable, alertable number). The auditor is added by subscribing — zero producer changes.

What you gain: **decoupling, buffering, replay, fan-out.** What you pay (the honest column):

1. **Eventual consistency everywhere.** "Uploaded" and "indexed" are seconds apart by design. UIs need the PENDING states from [D.2](D.2-the-two-phase-promise.md), and readers must tolerate staleness — or consult the store with the freshness SLO that [case study 09](../../case-studies/09-semi-supervised-platform.md) budgets.
2. **Debugging becomes archaeology.** No single stack trace crosses an event boundary. You need the correlation IDs from [X.3](../04-cross-cutting/X.3-the-stethoscope-on-the-system.md) on every event, or incidents become un-investigable.
3. **Schema evolution.** Events are contracts between teams that don't talk daily. A renamed field breaks a consumer you forgot existed. Evolve additively (new optional fields yes, renames no), or version event types.
4. **Ordering is per-key, not global.** A log with partitions (Kafka) guarantees order *within* a partition, and keys choose partitions (D.1's ring again). Events about the same document must share a key or the "update" may be processed before the "create."

## Exactly-once: the guarantee that comes apart in your hands

"Exactly-once delivery" — every event processed precisely once — is **impossible as stated**. The reason is a two-general problem you already own from [0.4](../00-start-here/0.4-networks-apis-and-the-request.md): the consumer processes the event, then crashes *before* committing its offset; on restart it reads the event again. Commit-then-process instead? Then you crash after committing but before processing, and the event is *lost*. No ordering of {process, commit} across a network survives a crash between the two. You cannot atomically "process and advance" across two systems.

What production systems offer instead is **exactly-once *effect*** — the observable outcome is as-if-once — assembled from two ingredients:

1. **Idempotent producers.** The producer tags each event with an idempotency key; the log's broker collapses retries into one entry (Kafka's idempotent producer does this with producer-sequence numbers). Solves *producer* retries causing duplicates.
2. **Idempotent / transactional consumers.** The consumer's processing and offset-commit become atomic *within a system boundary*. Kafka's answer: the consumer buffers output *to another Kafka topic* and commits both the read offset and the written messages in one broker-side transaction. Your processing is exactly-once **as long as the effect stays inside the log world.**

The moment your consumer's effect is external — writes to Postgres, an HTTP call, a bill charged — the broker's transaction can't cover it, and *you* must make the step idempotent. The standard pattern: a **dedupe table** — record the event ID in the same local transaction as the effect; on replay, see the ID, skip the work. This is precisely the idempotency-key discipline from [C.2](../03-agentic-system-design/C.2-the-tools-in-the-toolbox.md) and [0.4](../00-start-here/0.4-networks-apis-and-the-request.md), now applied to pipeline stages. The bridge bank said it best (Q-BR-2): *at-least-once delivery plus idempotent steps is the exactly-once illusion — and it's a good illusion, because you built it yourself and can test it.*

**Failure drill (do this in your head for every pipeline you design):** for each stage, ask — "this stage dies mid-processing and restarts, replaying the event: what happens?" If the answer is "the effect happens twice," you need a dedupe key or a transactional sink. If the answer is "I don't know," that's the finding.

## Where you'll meet this in the AI stack

- **Ingestion → index** is the canonical log pipeline (the [S.5](../05-design-studio/S.5-the-assistant-that-survives-restarts.md) capstone is built on it). Re-embedding a corpus after a model upgrade is *rewinding an offset*, not a re-crawl.
- **Feature pipelines.** A.1's online features are events computed from logs; the log is what lets you backfill a new feature for last month (point-in-time correctness — the leakage protection from [lab a3](../../labs/labs/track-a/lab-a3/README.md) — is only possible because the log remembers the past as it was, not as it is now).
- **Billing.** Token-usage events on a log; the billing job is a consumer; exactly-once *billing* is dedupe-keyed aggregation, because money must be exactly-once even though delivery never is.
- **Agent telemetry.** Every tool call as an event: replayable incident analysis (X.3's post-mortems become "seek to 14:02 and watch"), and the audit trail regulators will ask for.
- **Feedback loops.** Clicks/impressions as events feed both training (A.2's spiral) and evaluation (B.8's regression suite) from the same log — one substrate, two consumer groups, zero producer changes.

## The five questions this chapter should have planted

1. Which of my pipelines need *history* (replay) and which only need *delegation*? Am I using a log where I need one?
2. When my logic changes, can I reprocess last week? What's my retention, and who pays for it?
3. Which consumer is lagging right now, and what does its lag do to user-visible freshness?
4. For every stage: crash-replay — what happens? Where are my dedupe keys?
5. Do my events about the same entity share a partition key — and does anything downstream assume cross-key ordering?

---

**DO** — [lab d2](../../labs/labs/track-d/lab-d2/README.md)'s final section builds a two-stage log pipeline with a crash-injecting consumer; you'll watch duplicates appear without dedupe and disappear with an event-ID table.

**PERFORM** — Q-DS-7 through Q-DS-9 in the [distributed-systems bank](../../interview-prep/07-distributed-systems-questions.md) grade exactly-once narration, consumer-lag budgeting, and partition-key choice.

**REVIEW** — flashcards [Distributed Systems](../../interview-prep/flashcards/11-distributed-systems.md); the pipeline playground sim shows consumer lag becoming user-visible staleness.
