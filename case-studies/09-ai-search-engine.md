# Case Study: An AI-Powered Search Engine

*Hybrid retrieval + semantic answers over a web-scale corpus — the 'search with an AI answer box' reference (builds on a5 + coding-11).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** hybrid results (lexical + semantic) fused; an answer box with citations for question-like queries; freshness for news-like queries (minutes); query understanding (spell, entity, intent).
**Non-functional:** 200ms p95 for the results path; the answer box gets 600ms (async-rendered, results never wait for it) [heuristic budget]; index freshness tiers.
**Scale [illustrative]:** 1B pages, 100M queries/day.

## 2. Traffic, latency, and cost budgets

The fusion math from coding-11 at scale: BM25 and vector candidates fused by RRF per shard, then merged globally; the answer box runs only on the top-3 results (bounded grounding — never answer from unranked retrieval). Answer generation is a separate budget and a separate degradation path.

## 3. Architecture

```mermaid
graph LR
    Q[Query] --> QU[Query understanding: spell, entities, intent]
    QU --> LEX[(Lexical shards)]
    QU --> VEC[(Vector shards)]
    LEX --> RRF[Fuse per-shard RRF]
    VEC --> RRF
    RRF --> RER[Rerank top-20]
    RER --> RES[Results page]
    RER -->|top-3 + question intent| ANS[Answer box: cited, async]

```

The answer box is *opportunistic*: rendered only when (a) intent is question-like, (b) retrieval confidence clears a bar, (c) generation passes the cite-check — two-of-three honest modes otherwise: 'no confident answer' (fine), 'answers from results only' (fine), silence (better than wrong).

## 4. APIs and data model

```
GET /v1/search?q=...&page=1 -> {results[], answer?:{text, citations[]}, meta}
GET /v1/answer?q=...        -> {answer, citations, confidence}   # async path
```
Crawl budget per domain (the respectful-fetch layer from deep research, at search scale); index sharding by doc-id with per-shard recall sampling (the recall-drops-under-sharding measurement from Q-BR-8, made continuous).

Inverted index + vector index side-by-side (separate stores, one merge layer — the dual-index ops burden from coding-11's cost note is *the* engineering cost here); crawl frontier + CDC-style freshness tiers (news: minutes, popular: hours, tail: days).

## 5. Model/LLM lifecycle and evaluation

NDCG@10 on a standing human-graded set, re-run per ranking change; the answer box gets the RAG eval suite (faithfulness + citation-resolution, b8). Online: click-through at every position + answer-box trust surveys — the offline/online divergence budget (a8) is *expected*, documented, and re-anchored monthly.

## 6. Failure handling

Vector index degraded → lexical-only results (users notice slightly worse recall, not an outage). Answer box degraded → no box. Index corruption (rare, catastrophic) → per-shard rebuild from the forward index; the crawl frontier re-pulls — the DR plan is rehearsed quarterly, not written once.

## 7. Deployment and operations

Region-sharded everything; the crawl is its own fleet with its own budget (it can never starve serving — a capacity lesson from the search canon). Config-driven ranking weights with shadow-evaluated changes.

## 8. Engineering trade-offs (the honest list)

(1) **Answer on every query vs question-like only:** only question-like with confidence — wrong answers cost more trust than missing answers (the Air Canada lesson, priced). (2) **One merged index vs two:** two, always — the fusion IS the quality. (3) **Rerank everything vs top-20:** top-20; the 40-150ms is the last money spent, on the candidates that matter (B.5's ladder).
