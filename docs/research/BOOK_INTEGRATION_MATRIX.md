# Book Integration Matrix — verified concept coverage, before → after

Companion to `research/coverage-matrix.md` (round 6) — this matrix extends it with per-book concept lineage and implementation status for the round-7 upgrade. Classifications: **Fully covered / Partially / Missing / Outdated / Incorrect / Unverified**. Status: ✅ shipped this round, 🔶 partially shipped, ⬜ backlog.

Legend for coverage levels: L0 missing · L1 mentioned · L2 explained · L3 visualized · L4 implemented+tested · L5 exercised w/ failure drills.

## Book 1 — Designing Data-Intensive Applications (2nd ed.)

| Concept (verified TOC anchor) | Existing → | This round | Where it lives now |
|---|---|---|---|
| Replication, leader/follower, failover (ch.6) | L2 → | ✅ L4 | D.0, diagram 10, lab d1/d2 + distkv tests |
| Quorum consistency, R+W>N (ch.6) | L0 → | ✅ L4 | D.0, distkv (7 tests), playground *Replication lag* |
| Partitioning, consistent hashing, hot spots (ch.7) | L0 → | ✅ L4 | D.1, diagram 11, lab d1, playground *Cache & hot keys* |
| Transactions, 2PC, sagas (ch.8) | L0/L1 → | ✅ L3 | D.2, diagram 12, lab d1 drill |
| Consensus, Raft, linearizability (ch.10) | L0 → | ✅ L4 | D.3, diagram 13, lab d1 election drill |
| Stream processing, event logs, exactly-once (ch.12) | L1 → | ✅ L4 | D.4, diagram 14, lab d2 dedupe drill, playground *Backpressure* |
| Schema evolution / encoding (ch.5) | Partially — X.0 mentions | 🔶 | Backlog: one field-guide section in X.0 (additive evolution rules) |
| Batch vs stream, lambda (ch.11/12) | L2 (X.0) | — unchanged | X.0, A.5, diagrams 07 |
| Latency percentiles, tail amplification (ch.1) | L2 (0.4) | — unchanged | 0.4, lab x3 |
| Storage engines / indexes (ch.4) | Partially (B.3 IVF) | ⬜ | Backlog: LSM vs B-tree one-pager (candidate: one-pager 11) |

## Book 2 — Designing Machine Learning Systems

| Concept | Existing → | This round | Where |
|---|---|---|---|
| Problem formulation, business vs model metrics (ch.1/2) | Fully covered (A.0, 0.0) | — | A.0 |
| Data engineering, leakage, point-in-time (ch.3/4) | Fully (lab a3 canonical) | — | lab a3 |
| Feature engineering & stores (ch.5) | Fully (A.1, labs a1/a6) | — | A.1 |
| Offline eval & baselines (ch.6) | Fully (labs a8, b4) | — | lab a8 |
| Deployment, batch vs online (ch.7) | Fully (lab a4/x2) | — | lab a4 |
| Distribution shifts & monitoring (ch.8) | Fully (A.7, lab a7) | — | A.7 |
| **Continual learning, test in production (ch.9)** | L0 → | ✅ L3 | A.8 (3 regimes + honest catalog) |
| MLOps infra, registries (ch.10) | Partially | — | X.0 + diagram 01 (matrix citation fixed round 6) |
| Feedback loops (ch.8/11) | Fully (recommender module) | — | labs/code/recommender |

## Book 3 — LLM Engineer's Handbook

| Concept | Existing → | This round | Where |
|---|---|---|---|
| End-to-end LLM architecture (ch.1) | Partially → | ✅ L4 | **S.5 capstone** (all five layers + acceptance tests) |
| Data prep, RAG feature pipelines (ch.3/4) | Fully (labs b2/b3) | — | lab b3 |
| Embeddings & retrieval (ch.4/9) | Fully (labs a5/b2) | ✅ sim | playground *Vector similarity* |
| Fine-tuning (ch.5/6) | Fully (B.6, lab b6) | — | B.6 |
| Evaluation (ch.7) | Fully (rag_eval module) | — | labs/code/rag_eval |
| Inference optimization (ch.8/10) | Fully (x2, cheatsheet 15) | — | lab x2 |
| LLMOps & monitoring (ch.11) | Fully (x3, X.3) | — | X.3 |

## Book 4 — Agentic Reliability Engineering

| Concept (target, verified against public TOC) | Existing → | This round | Where |
|---|---|---|---|
| Agent observability (ch.2) | L4 (x3, c5) | — | X.3 |
| Resilience/recovery engine (ch.3) | L5 → | ✅ L5 | **lab c7** — the 8-step recovery flow (simulate→telemetry→diagnose→propose→approve→execute→verify→audit), module + tests |
| Reliability architecture, bounded autonomy (ch.4) | L4 (C.5, money gate) | ✅ | lab c7 approval gate + safe-stop conditions |
| Incident response pipeline (ch.5) | L2 → | ✅ L4 | lab c7 + field-note-style incident drill |
| Governed autonomy, human approval (ch.11) | L4 (C.5) | ✅ | c7's approver role (auto/manual/deny) |
| Simulation-driven reliability / chaos (ch.12) | L1 → | ✅ L4 | c7's fault-injection harness (correlated failures, dupes, timeouts) |
| Multi-agent failure isolation (ch.14) | L3 (C.3) | — | C.3, diagram 05 |

## Book 5 — AI Engineering

| Concept | Existing → | This round | Where |
|---|---|---|---|
| Foundation models & selection (ch.2) | Fully (B.6, b1) | — | B.6 |
| **Tokenizer / context budgets (ch.2)** | L0 → | ✅ L4 | B.9 + tokenizer module (7 tests) |
| Evaluation methodology (ch.3/4) | Fully (B.8) | — | B.8 |
| Prompt engineering (ch.5) | Fully (B.1) | — | B.1 |
| RAG & agents (ch.6) | Fully | ✅ sim | playground RAG tab (round 6) |
| Finetuning vs alternatives (ch.7) | Fully (B.6, lab b6) | — | lab b6 |
| Dataset engineering (ch.8) | Fully (dataset cards) | — | datasets/ |
| Inference optimization (ch.9) | Fully (x2) | — | lab x2 |
| AI application architecture + user feedback (ch.10) | L3 → | ✅ L4 | S.5 feedback loop + cost tiers |

## Priority backlog (from the ⬜/🔶 rows)

1. **P1** — Schema-evolution field guide (additive rules, versioned events) — extends D.4 + X.0; pairs with the S.5 event contract.
2. **P2** — LSM vs B-tree one-pager (storage engines) — pairs with B.3's IVF discussion.
3. **P2** — Mock interview 18: the S.5 capstone walk-through (rubric exists in S.5's failure matrix).
4. **P3** — Drift-taxonomy cross-link enrichment (A.7 ↔ ARE's incident chapters).
