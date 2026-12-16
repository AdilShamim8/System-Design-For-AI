# Research Coverage Matrix — round 6 research upgrade

Companion to `research/knowledge-map.md` (the concept map) and `docs/COVERAGE_MATRIX.md` (the repo-facing matrix this file feeds). Levels: **0** Missing · **1** Mentioned · **2** Explained · **3** Demonstrated visually · **4** Implemented + tested · **5** Evaluated through independent exercises and failure experiments.

Each row carries a **validation method** — how we know the level is true (per the mission: a file's existence never proves its implementation is correct).

## Layer 1 — Distributed systems foundations

| Concept | Source | Existing | Target | Improvement | Priority | Validation |
|---|---|---|---|---|---|---|
| Quorum reads/writes (R+W>N) | Dynamo; DDIA ch.6 | 0 | 4 | D.0 + lab d2 | P0 | module test asserts stale-read probability bound under N=3, R=W=2 |
| Leader election & failover | Raft; DDIA ch.6/8 | 0 | 3 | D.0 + diagram 10 | P0 | kill-the-leader exercise in lab d2, observed recovery |
| Consistent hashing + vnodes | Dynamo | 0 | 4 | D.1 + lab d1 | P0 | distkv test: one-node change moves ~1/N keys, not all |
| Hot partitions | DDIA ch.7 | 0 | 4 | D.1 + sim | P1 | sim shows skew; lab d1 exercise measures load spread |
| 2PC & coordinator failure | DDIA ch.8 | 0 | 3 | D.2 + diagram 12 | P1 | diagram + failure walk-through exercise (no code: honest about scope) |
| Sagas & compensation | DDIA ch.8 | 1 | 3 | D.2 canonical chapter | P1 | independent exercise: convert 2PC story to saga |
| Raft consensus | Raft paper | 0 | 4 | D.3 + lab d1 ext. | P1 | term/ election-timeout exercises; diagram 13 |
| Linearizability & read-your-writes | DDIA ch.9/10 | 1 | 3 | D.0 defines; Q-BR-9 deep dive stays | P2 | question-level validation |
| Event-driven + CDC | Helland CIDR 2015 | 2 | 3 | D.4 + diagram 14 + S.5 | P1 | capstone runs the pipeline end-to-end (module test) |
| Exactly-once | Confluent | 1 | 4 | D.4 + lab d2 exercise | P2 | dedupe exercise with measured duplicate rate |

## Layer 2 — ML systems

| Concept | Source | Existing | Target | Improvement | Priority | Validation |
|---|---|---|---|---|---|---|
| Continual learning / online updates | DMLS ch.9 | 0 | 3 | A.8 | P2 | decision-framework chapter + exercise; no code (no honest online dataset) |
| All other Layer-2 concepts | DMLS | 4-5 | 4-5 | unchanged — audit found them deep | — | existing module tests (recommender) |

## Layer 3 — LLM engineering

| Concept | Source | Existing | Target | Improvement | Priority | Validation |
|---|---|---|---|---|---|---|
| BPE tokenization mechanics | Sennrich 2016; AIE ch.2 | 0 | 4 | B.9 + tokenizer module | P1 | test: learned merges reproduce a known token split; OOV rate drops vs word-split |
| Cross-encoder reranking | (existing B.5) | 2 | 4 | lab b9 | P2 | measured nDCG before/after on the hybrid_search fixture |
| Everything else | — | 4-5 | 4-5 | unchanged | — | existing tests |

## Layer 4 — Agentic systems

| Concept | Source | Existing | Target | Improvement | Priority | Validation |
|---|---|---|---|---|---|---|
| Durable execution / checkpoint / resume | ARE Part II; Temporal docs | 0 | 5 | C.7 + lab c6 + durable_agent module | P0 | tests: crash-at-step-k resumes without re-executing completed steps; replay is idempotent |
| Everything else | — | 3-5 | 3-5 | unchanged | — | existing tests (agent module ×4) |

## Layer 5 — Production AI

| Concept | Source | Existing | Target | Improvement | Priority | Validation |
|---|---|---|---|---|---|---|
| Event-driven ingestion + RAG + agent + durability, integrated | LLM Handbook shape; AIE ch.10 | 0 | 4 | S.5 capstone | P1 | end-to-end module test: ingest → index → retrieve → agent answers with citation; crash-resume mid-episode |
| User feedback loop in architecture | AIE ch.10 | 3 | 4 | S.5 includes feedback path | P2 | capstone design exercise |

## The 80/20 statement

The audit showed 39 of 44 audited concepts already at level 4-5. The upgrade therefore spends its budget where the map shows 0→4 jumps: **quorum replication, consistent hashing, durable execution, BPE, and the integrated capstone** — exactly the five targets with "false-confidence or zero-coverage" risk. The 80/20 principle is a prioritization heuristic: we are not excluding the other 20% of source ideas; they are already covered by prior rounds (see `docs/COVERAGE_MATRIX.md` for the full board).
