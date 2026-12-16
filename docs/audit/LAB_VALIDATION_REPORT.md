# Lab Validation Report — Round 6

**Date:** 2026-12-16 · **Test suite:** 41/41 passed · **Validator:** ALL GREEN

## Executable modules (labs/code/) — all offline, seeded, deterministic

| Module | Tests | What's verified | Result |
|---|---|---|---|
| recommender | 3 | CF beats chance; popularity spiral; exploration shift | PASS [prior round] |
| hybrid_search | 3 | RRF k=60; hybrid rescues vocabulary miss; nDCG bounds | PASS [prior round] |
| rag_eval | 3 | faithfulness 1.0/0.0; hit@2; refuses without context | PASS [prior round] |
| agent | 4 | budget stop; money gate; +1-step recovery; errors-as-data | PASS [prior round] |
| server | 2 | admission control 503; p50<p95<1000 | PASS [this round, private-attr fix] |
| **distkv** (new) | 7 | ~1/N resize (measured 27%/400 vs 75% modulo); quorum survives 1 loss; 2 losses REFUSE; read repair heals stale; stale-leader term rejection; hot-key concentration; artifact shape | **PASS** |
| **durable_agent** (new) | 6 | crash-at-email: 2 calls → 1 send (dedupe); LLM outputs replay never recompute (4 calls, not 7); ambiguity bounded to pending step; budget survives crash; checkpoint bounds replay; artifact | **PASS** |
| **tokenizer** (new) | 7 | frequent words → 1-2 tokens; unseen words decompose (no OOV); run/running/runs share subwords; greedy merge order; determinism; count=cost primitive; honest byte-level gap (digits unseen in training) | **PASS** |
| **rerank** (new) | 6 | nDCG improves at every k; gold promoted when retrievable; recall ceiling (masked gold unrecoverable); buggy reranker worse than none; latency linear in k (k=50 CPU busts 800ms SLO); artifact | **PASS** |

## Lab READMEs (anatomy: README with parts, checkpoints, failure-injection checklists, system-design question)

d1 (ring-sharded store), d2 (quorums + exactly-once measured), c6 (durable agent drills), b9 (reranking measured) — all four follow the repo anatomy and reference the tested modules as SOLUTIONs. All 28 prior labs unchanged and green.

## Known limitations

- d2/b9's latency columns are heuristic cost models, labeled as such in the labs; swap in measured numbers on real hardware.
- rerank's cross-encoder is a feature-based surrogate (honest note in module + lab); methodology transfers to a real model.
- distkv is single-process (nodes are objects) — the pedagogy is the arithmetic, not the sockets, by design.
