---
chapter_id: "S.5"
title: "The Assistant That Survives Restarts: A Durable Enterprise Knowledge Assistant"
topic: "The flagship capstone — all five layers in one system"
track: capstone
bloom_stage: ["understand", "apply", "analyze", "evaluate", "create"]
est_read_minutes: 30
prerequisites: ["D.4", "B.5", "C.7"]
teaching_goal: "Design and build the integrating capstone: an event-driven knowledge assistant whose ingestion is a log, retrieval is hybrid+reranked, answers are agent-generated with durable episode state, and every component's failure mode is one you've already broken in a lab."
primary_diagram: "diagrams/14-event-pipeline.md"
status: stable
last_updated: 2026-12-16
---

# S.5 — The Assistant That Survives Restarts

This is the capstone the whole course aims at: **one system, all five layers, every failure mode already met.** You'll design it here, then build the minimal local version — the pieces exist as tested modules you've already run: hybrid search ([lab a5](../../labs/track-a/lab-a5/README.md)), reranking ([lab b9](../../labs/track-b/lab-b9/README.md)), the durable agent ([lab c6](../../labs/track-c/lab-c6/README.md)), and the ingestion log ([lab d2](../../labs/track-d/lab-d2/README.md)).

## The scenario (requirements first, always)

**"Acme's 4,000-person company gets an internal knowledge assistant. 100K documents today, 500/day added. 8,000 employees, peak 40 queries/sec. The answer must cite sources, must be fresh within 15 minutes of a document edit, must not lose an in-flight research task to a deploy, and Legal must be able to audit every answer."**

Extract the numbers that drive design:

| Requirement | Number | Design consequence |
|---|---|---|
| Corpus | 100K docs, ~1 KB–5 MB | chunked+embedded ≈ 2–10M vectors — sharded index (D.1) |
| Freshness | 15 min end-to-end | log-backed pipeline, consumer-lag SLO (D.4, Q-DS-8) |
| Peak QPS | 40/s, bursty | cached prefixes, admission control (lab x3), tier routing (B.6) |
| Durability | deploys must not kill episodes | event-sourced agent state (C.7, lab c6) |
| Auditability | every answer reconstructible | log every episode's citations (D.4 + X.3) |
| Budget | (you set it) | token metering per tenant (X.4, lab b1) |

## The architecture (one diagram, five layers labeled)

```mermaid
flowchart LR
    subgraph INGEST["LAYER 1+2: event-driven ingestion (D.4)"]
        U[doc upload / edit] -->|append| LOG[(the log —<br/>retention 7 days,<br/>keyed by doc_id)]
        LOG --> C1[chunker consumer] --> C2[embedder consumer] --> IDX[(sharded vector index<br/>+ BM25 store)]
    end
    subgraph SERVE["LAYER 3: hybrid retrieval (B.5)"]
        Q[user query] --> HYB[BM25 + vectors + RRF] --> RR[cross-encoder rerank<br/>k=20 → top-5]
    end
    subgraph AGENT["LAYER 4: durable agent (C.7)"]
        RR --> ENG[agent engine<br/>event-sourced episodes] --> LLM[LLM tier router]
        ENG --> TOOLS[tools: search, fetch, calc]
        ELOG[(episode log —<br/>checkpoints, idempotency keys)]
        ENG -.-> ELOG
    end
    subgraph PROD["LAYER 5: production (X.*)"]
        IDX & ENG --> MON[lag + freshness + cost dashboards]
        ENG --> FB[feedback: citations clicked,<br/>answers flagged] -->|append| LOG
    end
```

Walk every arrow once, out loud — the interview version of this capstone IS the walk-through:

1. **Upload appends `DocUploaded`** — the API does nothing else. The 15-min freshness budget starts here and decomposes into consumer lags (Q-DS-8's dashboard: per-group lag, end-to-end p95, SLO line).
2. **Chunker and embedder are separate consumer groups** — the embedder can be rewound after a model upgrade without re-uploading (D.4's replay superpower; also your answer to "we changed embedding models, now what?").
3. **The index is sharded + replicated** — D.1's ring decides placement; hot partitions follow *query topics* (the LLM-era skew), so the plan is salting + cache.
4. **Queries run hybrid + rerank** — stage one recalls k=20 (the measured break-even from lab b9), stage two re-scores, only then does the agent see the top-5 with citations.
5. **The agent is durable** — every episode is an event log with checkpoints and idempotency keys; a deploy mid-episode costs one step of ambiguity (lab c6's crash matrix proved it).
6. **Feedback is another producer on the same log** — clicked citations and flagged answers feed the eval suite (B.8) and the retrieval tuning, closing A.8's loop *without* touching model weights — the continual-learning compromise, embodied.

## The failure-mode matrix (the part that gets you hired)

For each component: **what breaks, how you know, what happens.** Every row is something you already broke in a lab — this table is the course's five-stage method compressed into a review checklist.

| Failure | Detection | Behavior (designed, not hoped) |
|---|---|---|
| Embedder pod dies mid-batch | consumer lag alarm | offset replays; dedupe on event ID ⇒ no double-embed (d2) |
| Poison document wedges chunker | group stuck at offset k | dead-letter + skip + alert (D.4 drill 3) |
| One shard's replicas lag | replica-lag dashboard | freshness-critical reads route to primary (D.0) |
| Viral topic hammers 3 shards | hot-node QPS | cache → salt → move → reject ladder (D.1) |
| LLM provider 500s mid-episode | tool error event in log | retry with backoff → degrade tier → park episode (C.7 + 0.4) |
| Deploy kills agent pods | pod restarts | episodes resume from checkpoints; 0 re-billed LLM calls (c6) |
| Tenant blows budget | metering alarm | throttle that tenant, not everyone (X.1, X.4) |
| Bad answer reaches users | feedback events | eval regression suite runs on flagged pairs (B.8) |

## The minimal local build (this week's project)

Everything below runs on a laptop, offline, `$0`, seeded — the "minimal local implementation before optional advanced deployment" rule:

1. **Ingestion** (~30 lines): an append-only list of `{event_id, doc_id, action, content}` — the log from lab d2. Consumers are functions advancing an offset; the crash-injector is a `raise` at step k.
2. **Index** — reuse `labs/code/hybrid_search` (BM25+RRF, tested). For vectors, lab a5's FAISS IVF; for the minimal build, BM25 alone is honest (say so — and say what it costs: vocabulary-miss queries).
3. **Rerank** — `labs/code/rerank` (the fixture's feature surrogate; swap in a real cross-encoder when online).
4. **Agent** — `labs/code/durable_agent` (the engine, dedupe email → your citation-writing tool), with the money gate from `labs/code/agent`.
5. **The acceptance test (write it FIRST):**
   - ingest 50 docs → all 50 searchable within the offset-lag budget
   - ask 10 fixture questions → ≥8 cite the right doc (the rerank fixture's grades)
   - kill the agent mid-episode → resume → 0 duplicate side effects, 0 re-billed LLM calls
   - inject a poison doc → pipeline skips it, dead-letters it, keeps flowing

That acceptance test IS the capstone's definition of done — and it's four pytest functions, not a vibe.

**Advanced deployment (optional, later):** real vector DB, real LLM API, real Kafka/S3-backed log, real K8s. The design is unchanged; the modules swap. That's the test that the architecture is real.

## What to say when asked "design me an enterprise knowledge assistant"

The 40-second skeleton: *"Event-driven ingestion on a log — that's my freshness budget and my replay superpower. Sharded, replicated hybrid index with rerank at the measured k. The answering agent is event-sourced and durable — deploys don't kill episodes. Everything meters to a tenant; feedback events close the loop into eval without touching weights. Here's my failure-mode matrix — each row is a thing I've actually broken in a lab, and the acceptance test is four pytest functions."*

Then draw the diagram. Then survive the follow-ups — every one of which is a chapter you've now read, a lab you've now run, and a question in bank 07 you've now answered.

---

**DO** — build it: the four acceptance tests above, from the tested modules. Budget: a weekend.

**PERFORM** — mock 18 in the round-6 additions grades exactly this design; the failure-mode matrix is the rubric.

**REVIEW** — you have now touched every layer. Reread [0.0](../00-start-here/0.0-the-friday-night-problem.md) — the Friday-night problem — and notice you can now design the whole system you couldn't sketch on day one. That was the point.
