# Curriculum Coverage Matrix

**Generated from the audit (`docs/audit/REPOSITORY_AUDIT.md` §5), 2026-12-13.** Maps every knowledge domain from the curriculum charter against actual files. Legend: ✅ fully covered (canonical chapter + lab + interview layer) · 🟡 partial (covered somewhere, not canonical) · ❌ gap (scheduled fill below) · ➖ intentionally out of scope (vendor-neutral choice, documented).

The rule this matrix enforces: **no new content without a row justifying it.** Gap fills land in priority order; each links back here.

## Foundations

| Concept | Status | Where |
|---|---|---|
| Distributed systems basics | ✅ | `0.0` (Friday night problem), `0.3` (boxes/arrows), bridge bank Q-BR-7/8 |
| Latency & throughput | ✅ | `0.2` (six words), cheatsheet 5, drills 07/07b |
| Consistency (eventual, read-your-writes) | ✅ | Q-BR-9, one-pager 07, mock 7 |
| Caching (exact, semantic) | ✅ | `B.4`*, lab b5, Q-BR-6 |
| Queues & async | ✅ | Q-BR-2/7, lab x3 backlog |
| Capacity planning & cost estimation | ✅ | drills 07/07b (24 drills), `X.4`, lab b1 |
| Scalability math (10x questions) | ✅ | every mock's curveballs, drills |
| **APIs & networking for AI systems** | ✅ **filled F1** | `chapters/00-start-here/0.4-networks-apis-and-the-request.md` |
| **Load balancing** | ✅ **filled F1** | `0.4` load-balancer section + bridge bank |

## ML Systems

| Concept | Status | Where |
|---|---|---|
| Data engineering / quality | ✅ | `A.1` (recipe box), lab a1, Q-ML-2 |
| Data leakage | ✅ | lab a3 (the canonical treatment), Q-ML-5 |
| Feature engineering & stores | ✅ | `A.1`, lab a1/a6, diagrams 06, Q-ML-6 |
| Training pipelines | ✅ | `A.0`, lab a6 |
| Model registries | ✅ | lab a6, Q-ML-8 |
| Online vs batch inference | ✅ | lab a4/x2, diagrams 01 |
| Recommendation systems | ✅ | `A.2`, labs a2/a8, one-pager 01 |
| Search ranking | ✅ | `A.3`, lab a5, coding-11, one-pager 02 |
| Fraud detection | ✅ | `A.5`, lab a3 (+F2 streaming extension), a4 calibration, mock 3 |
| Forecasting | ✅ | lab b4-adjacent drills, one-pager 03 |
| Monitoring & drift | ✅ | `A.7`, lab a7, X.1 |
| Experimentation | ✅ | lab a8, Q-ML-14, mock 6 |
| Cold-start | ✅ | a8, Q-ML-7 |

## Generative AI Systems

| Concept | Status | Where |
|---|---|---|
| LLM architecture (system view) | ✅ | `B.0`*, Q-GEN-1 |
| Tokenization & context windows | ✅ | `B.1`*, lab b1 |
| Embeddings & vector indexes | ✅ | lab a5/b2, diagrams 09, Q-BR-8 |
| Hybrid retrieval & reranking | ✅ | lab a5, coding-11, B.5* |
| RAG | ✅ | `B.2`, labs b2/b3, diagrams 02 |
| Structured outputs | ✅ | lab b7, Q-GEN-12 |
| Prompt management | ✅ | lab b7, mock 5 |
| Inference serving & batching | ✅ | lab x2, diagrams 07 |
| Caching (prompt/semantic) | ✅ | lab b5, Q-BR-6 |
| Multimodal | 🟡 | `B.7` (intro only — deliberate: depth later) |
| Safety & injection | ✅ | lab c3, b7 |
| Economics | ✅ | `X.4`, lab b1, deck 10 |
| Fine-tuning & adaptation | ✅ | `B.6`, mock 10 |
| Evaluation | ✅ | `B.8`, lab b8, diagrams 08 |
| **Quantization** | ✅ **filled F3** | `cheatsheets/15-quantization-serving.md` + lab x2 |
| **MCP / tool protocols** | ✅ **filled F4** | `C.2` + `C.6b` (MCP as infrastructure) |

## Agentic AI Systems

| Concept | Status | Where |
|---|---|---|
| Agent loops | ✅ | `C.1`, lab c1, diagrams 04 |
| Planning | 🟡 | `C.1` (loop-phase planning) — decomposition depth is backlog |
| Tool calling & contracts | ✅ | lab c2 (the six-item contract) |
| Memory & state | ✅ | `C.4`, Q-AG-9 |
| Durable execution | ❌→✅ | `C.7` (round 6), lab c6, `labs/code/durable_agent` — was falsely ✅ (citations didn't resolve) |
| Orchestration | ✅ | `C.3`, diagrams 05 |
| Multi-agent | ✅ | `C.3`, Q-AG-11 |
| Human approval gates | ✅ | c2's grid, mock 8 |
| Bounded execution (budgets) | ✅ | lab c1 |
| Observability & trajectories | ✅ | lab x3/c5 |
| **Sandboxing & permissions** | ✅ **filled F5** | c2 grid + `interview-prep/sandboxing-and-permissions.md` |
| Interoperability protocols (MCP) | ✅ **filled F4** | (same fill as GenAI row) |

## Infrastructure & Production

| Concept | Status | Where |
|---|---|---|
| GPU capacity math | ✅ | drills, mock 10/14 |
| Model serving & autoscaling | ✅ | lab x2/x3, Q-BR-11 |
| Degradation ladders | ✅ | x3, every mock |
| CI/CD for AI | ✅ | lab b2, Q-CC-13 |
| Observability | ✅ | `X.1`, lab x1, Q-AG-10 |
| Incident response | ✅ | `X.5`, Q-CC-15 |
| Data privacy & residency | ✅ | Q-CC-11, mock 7 |
| Security (injection, secrets) | ✅ | lab c3, audit §6 |
| FinOps | ✅ | `X.4`, deck 10, coding-12 |
| Containers/K8s for inference | ➖ | out of scope by charter (vendor-neutral, zero-cloud); the concepts that matter (batching, queues, autoscaling logic) are covered in x2/x3 — documented decision |
| Disaster recovery | 🟡 | Q-CC-14 touches it; **backlog**, not scheduled this round |

## Advanced Systems

| Concept | Status | Where |
|---|---|---|
| Multi-tenant AI platforms | ✅ | mock 12, lab cap2 |
| Enterprise AI assistants | ✅ | mock 1, cap1 |
| Voice systems | ✅ | mock 9/14 |
| Coding agents | ✅ | mock 10, cap3 |
| Deep research agents | ✅ | mock 11 |
| Real-time AI | ✅ | mock 14 |
| Case-study layer | ✅ | Phase 6 adds `case-studies/` (build-oriented, mock-disjoint) |

---

## Scheduled gap fills (this round)

| ID | Fill | Type | Lands |
|---|---|---|---|
All five fills landed (F1: `0.4` chapter · F2: lab a3 extension D · F3: cheatsheet 15 · F4: chapter `C.6b` · F5: `interview-prep/sandboxing-and-permissions.md`). Rows above are ✅; the matrix and reality were updated in the same round — the validator keeps links honest from here.

---

## Round 7 — the executable-evidence pass (2026-12-22 mission)

Twelve new `labs/code/` modules, each justified by this rule: the concept
was already covered as *reasoning*; the module adds the *measured,
seeded, tested* layer the evidence contract (`docs/STYLING.md`) demands.
No new chapters; no renumbering; every module grounds to existing
chapters/labs/questions.

| Module | Concept it makes executable | Grounds to |
|---|---|---|
| `drift_monitor` | PSI/KL/concept drift detectors | A.7, X.1, lab a7 |
| `ab_testing` | sample size, peeking inflation, novelty washout | a8, Q-ML-14, mock 6 |
| `semantic_cache` | exact vs semantic cache, the false-serve trap | B.4, Q-BR-6 |
| `idempotency` | exactly-once effect accounting | C.7, Q-AG-17/16 |
| `circuit_breaker` | failure isolation, the three-state machine | X.2, Q-CC-12 |
| `backpressure` | drop-tail vs drop-oldest, the whose-loss trade | X.3, lab x3, Q-BR-2 |
| `embeddings` | collision-free surface embedding, OOV limits | B.3, lab b5 |
| `rate_limiter` | the four classic algorithms, boundary artifact | 0.4, lab x2 |
| `timeout_retry` | backoff without jitter still synchronizes | X.2, Q-CC-11, FN-02 |
| `mcp_tools` | MCP obligations: skew, bounded responses, injection | C.6b, Q-AG-4/5 |
| `context_engineering` | budget packing arithmetic, cost-per-fact | B.0, X.4, B.6 |
| `artifact_writer` | the shared evidence convention | AGENTS rule 1/3 |

Each module: deterministic, stdlib-only, seeded, <2s, tested in CI
(`tests/`), writing a JSON artifact to `docs/audit/artifacts/` with the
git SHA. Curriculum-integrity fixes landed first (Q-AG-14 duplicate →
Q-AG-17; README/ROADMAP/PROGRESS/AGENTS count reconciliation; four
missing PROGRESS lab entries).

---

## Round 8 — the 2026-12-23 executable pass

Seven more `labs/code/` modules, same rule as round 7: concept already
covered as reasoning; the module adds the measured layer. Two were
genuinely uncovered as *runnable* concepts (eviction, delivery
semantics); five deepen existing chapter teachings.

| Module | Concept it makes executable | Grounds to |
|---|---|---|
| `cache_eviction` | eviction policies + scan resistance | B.4, Q-BR-6 |
| `leaky_bucket` | shaping vs admission control | 0.4, lab x2 |
| `delivery_semantics` | at-least-once + idempotency = exactly-once effect | D.4, Q-BR-2 |
| `dynamic_batching` | the throughput/latency window trade | a4, B.1 |
| `model_routing` | cost/quality tiered routing | X.4, coding-12 |
| `load_balancer` | count-vs-work balancing, affinity redistribution | 0.4, Q-BR-3, D.1 |
| `distributed_lock` | TTL leases, split-brain, fencing tokens | lab d2, D.4 |

Suite 141 → 194 tests; every module deterministic, seeded, artifacted
with git SHA.

---

## Round 9 — the 2026-12-24 executable pass

Nine more `labs/code/` modules from the recovery report's H-register
(topics verified as taught-nowhere-as-runnable). Same rule: concept
already taught as prose or missing entirely; the module adds the
measured layer, grounded to existing chapters/questions.

| Module | Concept it makes executable | Grounds to |
|---|---|---|
| `leader_election` | Raft election + log replication (the flagship gap H-01) | D.3, diagrams/13 |
| `quantization` | precision/cost tier + the eval-gate lesson (H-02) | B.0, X.4 |
| `message_queue` | poison, retry policy, DLQ routing (H-03) | Q-BR-2 |
| `db_index` | B-tree vs scan, the selectivity ladder (H-04) | Q-BR-1, a4 |
| `event_ordering` | Lamport/vector clocks, the causality theorem (H-05) | D.4 |
| `tracing` | span trees, critical path re-routing (H-07) | X.2 |
| `capacity_estimator` | back-of-envelope across three product shapes (H-08) | banks' step 4 |
| `ann_vs_exact` | recall@k vs scan cost, the nprobe knee (H-09) | B.2, Q-B4 |
| `kv_cache` | prefill/decode asymmetry, prefix-cache economics (H-10) | B.0, B.2 |

H-06 (retry amplification) remains open: `timeout_retry` measures the
retry ladder but no module measures the *amplification* multiplier
under fan-out — recorded honestly as remaining work.
