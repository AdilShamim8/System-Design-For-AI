# Case Study: Real-Time Fraud Detection

*The 100ms decision loop: streaming features, a calibrated model, and money-priced thresholds (builds on Lab a3 + mock 3).*

> **What this layer is:** original educational reference architectures — not claims about any real company's infrastructure. Publicly documented facts (when cited) are separated from proposed designs. Numbers marked **[illustrative]** are derived, not measured; derive your own from your constraints. The interview *walkthrough* of the same system lives in `interview-prep/mock-interviews/`; this page is the **build view**.

## 1. Requirements and assumptions

**Functional:** score every card transaction in <100ms end-to-end (network included); velocity features (per-card, per-device, per-merchant windows); manual-review queue for gray-zone scores; chargeback labels feed training.
**Non-functional:** p99 <100ms; feature staleness <2s for velocity counters; fail-closed-ish (score with degraded features + flag, never auto-approve on errors); 24/7.
**Scale [illustrative]:** 30M cards, 2K transactions/s peak (holiday), ~0.2% fraud.

## 2. Traffic, latency, and cost budgets

Budget: feature fetch 10ms (hot store) + model 5-15ms (GBT) + rules 5ms + network ~30ms → fits with margin. Velocity counters live in Redis-class storage (card_id → {count_1h, count_24h, amount_7d, uniq_merchants_24h}), updated per event; a read-race means a window may miss the *previous* transaction for ~50ms — name it, accept it, monitor it.

## 3. Architecture

```mermaid
graph LR
    TX[Card txn event] --> FS[(Feature store: velocity counters)]
    TX --> SC{Score: GBT model}
    FS --> SC
    SC --> DEC{Decision by cost curve}
    DEC -->|approve| A[Auth onward]
    DEC -->|review| R[Manual queue]
    DEC -->|block| B[Decline + reason code]
    CHG[(Chargebacks, matured)] --> TRAIN[Weekly retrain, point-in-time join]
    TRAIN --> SC

```

The threshold is three numbers, not one: block above the money-optimal point, review the band around it (humans see the model's top features — explainability as workflow), approve below. All three come from the cost matrix (a3): $8 avg fraud loss vs $2 avg false-positive friction, re-fit monthly.

## 4. APIs and data model

Internal service; the product API is the decision record: score, decision, top-3 contributing features (hashed names — privacy), model_version — logged per transaction, queryable for disputes. The dispute answer and the model-debug answer are the same artifact (X.3's traces-are-the-product).

event stream (Kafka-class, partitioned by card_id — ordering per card) → features table (hot, TTL'd) + long-term store for labels. The **point-in-time join** is the training pipeline's heart (a6/a3): labels mature up to 60 days; the join must use features as they were at decision time, or the model learns to see the future.

## 5. Model/LLM lifecycle and evaluation

Weekly retrains on matured labels; champion/challenger with PSI drift checks (a7) on features AND score distribution; a sudden score-distribution shift pages a human before fraud losses do — the monitor watches the monitor's inputs.

## 6. Failure handling

Feature store down → score with the model's fallback features + force review-band (degrade, don't die, don't auto-approve). Model server down → rules-only mode (velocity caps + blocklists), documented and drilled. The fail-open question is answered in design, not at 3AM.

## 7. Deployment and operations

Stream partitioned by card for per-key ordering; model servers scaled on queue depth; the review queue is a real product surface with SLAs. Chargebacks arrive by batch daily; maturity windows per issuer.

## 8. Engineering trade-offs (the honest list)

(1) **Model-only vs rules+model:** rules handle the known-fraud classes instantly and auditably; the model handles the gradient — keep both, feature-ize the rules later. (2) **100% streaming features vs batch+stream:** batch for slow aggregates, stream for velocity — two stores, one fetch, one budget. (3) **Block/review/approve bands vs single threshold:** bands cost a human-review team; single thresholds silently bleed money — price both.
