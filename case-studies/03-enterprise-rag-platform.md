# Case Study: An Enterprise RAG Platform

*Multi-tenant, permission-aware retrieval over company documents — the platform a real 'chat with your knowledge base' product becomes.*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** connectors (drive, wiki, tickets) ingest per tenant; permission-aware retrieval (users see only what they could open); cited answers; per-tenant eval sets.
**Non-functional:** permission checks add <10ms; corpus freshness within 15 min for hot connectors; per-tenant quotas and cost attribution; SOC-2-style audit trail.
**Scale [illustrative]:** 200 tenants, mean 50K docs each (10M chunks), 500 concurrent users platform-wide.

## 2. Traffic, latency, and cost budgets

Embedding 10M chunks × 1,536d ≈ 60GB fp32 — fp16 halves it; per-tenant shards keep permission scoping physical, not logical (a tenant's docs never leave its shard — isolation beats query speed here). Ingest: CDC from connectors (Q-BR-10's debounces), chunking structure-first (Lab b3). Query: hybrid + RRF + rerank on tenant-shard, cite with corpus version stamps (Q-BR-9).

## 3. Architecture

```mermaid
graph LR
    C[Connectors: drive, wiki, tickets] --> ING[Ingest: parse, chunk, embed]
    ING --> V[(Vector store, per-tenant shards)]
    ING --> L[(Lexical index, per-tenant)]
    Q[User query] --> AUTH[Permission scope: user's groups -> ACL filter]
    AUTH --> H[Hybrid retrieve: ANN + BM25, RRF]
    H --> RR[Rerank top-20 cross-encoder]
    RR --> GEN[Generate with citations]
    GEN --> EVAL[Output checks + trace]

```

Permissions are resolved BEFORE retrieval: the ACL expansion (user → groups → doc IDs allowed) becomes a filter on the shard — the model never sees, and can never leak, a document the user can't open. That's the design's single most important decision: permission-aware retrieval beats post-hoc answer filtering every time.

## 4. APIs and data model

```
POST /v1/tenants/{t}/query  {question, top_k} -> {answers:[{text, citations[{doc,version,span}]}]}
POST /v1/tenants/{t}/ingest  {connector, since} -> {job_id}   # async, idempotent per cursor
GET  /v1/tenants/{t}/eval/latest -> {faithfulness, retrieval_hit@5, latency_p95}
```
Per-tenant everything: quotas (429s are tenant-scoped so one heavy tenant can't starve others), cost attribution from the metering tags, eval runs on the tenant's own golden set.

doc(id, tenant, acl_groups[], source, updated) → chunk(id, doc_id, text, embedding, corpus_version) with content-hash dedupe (Q-BR-10: 60-80% of edits don't change chunks). Corpus version increments per ingest; caches and citations stamp it — stale citations become detectable, not just theoretical.

## 5. Model/LLM lifecycle and evaluation

Per-tenant golden sets (20-50 real questions, human-graded) run on every prompt or index change — the tenant's eval is part of the contract (Lab b8's harness, per tenant). Drift watch on retrieval scores; a falling hit@5 triggers a chunking/embedding review, not a shrug.

## 6. Failure handling

Connector down: last-known corpus serves with a staleness badge (honesty over silence). Embedding model deprecation: the Q-GEN-10 migration — dual-index, per-tenant cutover, never mix versions in one query. Retrieval empty → 'no documents match' with the filters shown, never a confabulated answer.

## 7. Deployment and operations

Per-tenant index shards on a managed vector store; ingest workers per connector type; nightly re-embed only changed chunks (hash-diff). The audit trail (who queried, what was cited, which model version) is cold storage with a 12-18mo clock (Q-AG-11's tiering).

## 8. Engineering trade-offs (the honest list)

(1) **Physical vs logical tenancy:** physical shards cost 20-30% more infra and buy isolation + simpler compliance — the correct default for enterprise. (2) **ACL filter vs re-rank permission scoring:** filter, always — scoring implies leakage is merely unlikely. (3) **Sync vs async connector pulls:** async cursors with idempotent jobs; sync pulls couple your availability to the customer's wiki.
