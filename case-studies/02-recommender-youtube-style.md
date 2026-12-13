# Case Study: A YouTube-Style Recommender

*The three-stage recommendation pipeline — retrieval, ranking, re-ranking — as a buildable reference (mirrors the course's Track A).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** a personalized home feed per open; watch-next recommendations; freshness (new videos surface within hours); 'not interested' and watch-time-aware quality.
**Non-functional:** <200ms to assemble a page; 100M users, 10M videos, ~50M candidate pool; A/B everything (Chapter a8's discipline).
**Scale assumptions [illustrative]:** 60M DAU × 10 opens × (100 feed items each), training data = ~600M daily impressions with watch signals.

## 2. Traffic, latency, and cost budgets

Retrieval must touch ~500 candidates and score them in ~50ms total: ANN + co-visit + trending, fused. Ranker: pointwise GBT/small-net, ~10ms for 100 items. Re-rank (diversity, caps, freshness) ~5ms. Training: daily batch on yesterday's logs plus a weekly deep refresh — measured patterns from the course's a2/a6 labs transfer directly.

## 3. Architecture

```mermaid
graph LR
    U[User opens app] --> CG[Retrieve ~500: ANN + co-visit + trends]
    CG --> RK[Rank: pointwise model, ~100 in 10ms]
    RK --> RR[Re-rank: diversity, freshness, caps]
    RR --> PAGE[Feed rendered]
    PAGE --> LOG[(Impressions, watches, clicks -> tomorrow's training)]

```

Multiple retrieval sources fused with RRF (the hybrid lesson — they fail differently); the ranker uses shared features (user embedding, video embedding, context: time-of-day, device); re-rank enforces business rules: max 2 videos per channel, at least 1 fresh item per page, exploration quota ~5% (a8's lesson made mechanical).

## 4. APIs and data model

No public API — the feed is internal. The product surfaces: home feed, watch-next rail, search-personalization. 'Not interested' and explicit follows are *strong* signals fed to the ranker as features, not rules (rules don't generalize; the model should learn).

Video table + embeddings table (768d float16 — 10M videos ≈ 15GB, fits a sharded ANN index per Lab b2's math) + user-embedding table refreshed on session end + impression log partitioned by day. The **impression log is the contract:** anything not logged with (user, item, source, position, served_model_version) is invisible to learning and to debugging.

## 5. Model/LLM lifecycle and evaluation

Two-tower retrieval retrained daily; ranker retrained daily with a champion/challenger gate (a6); online A/B for anything user-facing — offline metrics are directional only (a8's measured offline/online flips). Guardrail metrics: watch time AND satisfaction proxies AND diversity metrics, pre-registered.

## 6. Failure handling

If retrieval degrades (stale index), the feed falls back to trending+editorial — a visibly worse but alive page. If the ranker times out, serve retrieval order (less good, still personalized). Never show an empty feed; cache last-good page per user for 60s.

## 7. Deployment and operations

Feature store (user/video aggregates) + training cluster + online model servers co-located with ANN shards. Model versions roll by canary on 1% of traffic; the impression log's model_version column is how every A/B and rollback stays attributable.

## 8. Engineering trade-offs (the honest list)

(1) **Single ranker vs per-surface models:** start single — per-surface only when metrics demonstrably diverge. (2) **Fairness/diversity as features vs re-rank rules:** rules are auditable and cheap — keep them in re-rank. (3) **Real-time user updates vs session-batch:** batch is 10x simpler and captures 90% of value; go real-time only for session-bound signals.
