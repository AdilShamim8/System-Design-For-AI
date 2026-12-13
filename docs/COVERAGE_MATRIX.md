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
| **APIs & networking for AI systems** | ❌ → **filled: [F1]** | new: `chapters/00-start-here/0.4-networks-apis-and-the-request.md` |
| **Load balancing** | 🟡 → **filled: F1 §** | bridge bank mentions only; F1 gives it a canonical section |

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
| Fraud detection | ✅ | `A.5`, lab a4, mock 3 — plus **[F2]** hardens the systems treatment |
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
| **Quantization** | 🟡 → **filled: [F3]** | named in x2; F3 canonicalizes |
| **MCP / tool protocols** | ❌ → **filled: [F4]** | F4 inside the agents track |

## Agentic AI Systems

| Concept | Status | Where |
|---|---|---|
| Agent loops | ✅ | `C.1`, lab c1, diagrams 04 |
| Planning | ✅ | `C.2`, Q-AG-3 |
| Tool calling & contracts | ✅ | lab c2 (the six-item contract) |
| Memory & state | ✅ | `C.4`, Q-AG-9 |
| Durable execution | ✅ | Q-AG-13, mock 8 |
| Orchestration | ✅ | `C.3`, diagrams 05 |
| Multi-agent | ✅ | `C.3`, Q-AG-11 |
| Human approval gates | ✅ | c2's grid, mock 8 |
| Bounded execution (budgets) | ✅ | lab c1 |
| Observability & trajectories | ✅ | lab x3/c5 |
| **Sandboxing & permissions** | ❌ → **filled: [F5]** | F5 extends the c2 grid |
| Interoperability protocols (MCP) | ❌ → **filled: F4** | (same fill as GenAI row) |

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
| F1 | `0.4-networks-apis-and-the-request.md` — one canonical foundations chapter: requests, APIs, load balancers, retries (the bridge the bridge-bank assumed) | chapter | Phase 3 |
| F2 | Fraud-detection systems hardening: extend lab a4's DATA.md with the streaming-feature design notes the mock-3 answer assumes | lab extension | Phase 3 |
| F3 | Quantization & serving efficiency: canonical section added to the x2 lane as a cheatsheet-anchored note (`cheatsheets/15-quantization-serving.md`) | cheatsheet | Phase 3 |
| F4 | MCP & tool protocols explained: `chapters/03-agentic-system-design/C.6-mcp-and-tool-protocols.md` | chapter | Phase 3 |
| F5 | Sandboxing & permissions: extend the c2 grid — `interview-prep/` companion + chapter section | doc + section | Phase 3 |

Each fill updates this matrix's row to ✅ in the same commit, so the matrix is never stale.
