# Research Upgrade Audit — Round 6

**Reviewed commit SHA:** `0545a7d` (686 commits) · **Audit date:** 2026-12-16
**Auditor:** AI agent under the maintainer's standing one-commit-at-a-time protocol
**Baseline:** `pytest` 15/15 passed · `validate_content.py` ALL CONTENT CHECKS GREEN · live site 200 at https://adilshamim8.github.io/System-Design-For-AI/

**Method.** Every finding below was verified by direct inspection (file reads, greps, test runs), not inferred from file existence. Two parallel investigations fed this audit: (a) a verification pass on the five reference books' public catalogs, tables of contents, and companion-repository licenses; (b) a layer-by-layer coverage inventory of all 338 Markdown files, the five executable modules in `labs/code/`, the nine diagram notes, and the counting metadata.

---

## 1. Book verification results (Phase 1 preliminary)

All five books verified to exist, with three corrections to the mission brief:

| Book | Author(s) | Status | Key correction |
|---|---|---|---|
| Designing Data-Intensive Applications, 2nd ed. | Martin Kleppmann **and Chris Riccomini** | Published March 2026, 14 chapters | **Co-authored** (1st ed. was Kleppmann alone); ch. 7 renamed "Sharding" |
| Designing Machine Learning Systems | Chip Huyen | Published May 2022, 11 chapters | Companion repo `chiphuyen/dmls-book` has **no license** — treat as all-rights-reserved |
| LLM Engineer's Handbook | Paul **Iusztin**, Maxime Labonne (Packt) | Published Oct 2024, 11 chapters | Published by **Packt** (distributed on O'Reilly's platform); companion repo is MIT |
| AI Engineering | Chip Huyen | Published Jan 2025, 10 chapters | Companion repo `chiphuyen/aie-book` has **no license** — summaries only, no copying |
| Agentic Reliability Engineering | Dávid Jámbor (O'Reilly) | Final release Dec 2026 (print Jan 2027), 15 chapters in 4 parts | Exists and URL is valid; `0642572294809` is an O'Reilly product ID, not an ISBN; **no companion repo exists** |

**Access status:** no authenticated O'Reilly access was used. Only public catalog pages (via search-indexed listings, since direct oreilly.com fetches are bot-blocked), publisher metadata, and the authors' official sites were consulted. No book content, chapter text, exercises, or diagrams were copied or paraphrased section-by-section. Full provenance: `research/source-registry.yaml`.

## 2. Repository baseline (verified)

- **Content inventory (all counts independently re-verified):** 40 chapters · 28 labs (25 + 3 capstones) · 67 bank questions · 16 mocks · 12 coding problems · 232 flashcards in 10 decks · 10 one-pagers · 15 cheatsheets · 10 case studies · 12 field notes · 12 dataset cards (13 counting the README quirk) · 9 diagram notes.
- **Executable modules:** 5 (`recommender`, `hybrid_search`, `rag_eval`, `agent`, `server`), 15 tests, all offline/seeded, artifacts in `docs/audit/artifacts/`.
- **Website:** deployed and live (verified 200 on home + deep routes); auto-deploys on push.
- **Broken relative links:** zero (independent sweep over all 338 md files).

## 3. Layer-by-layer findings (the honest map)

Classification: **Verified complete / Partially complete / Broken / Missing / Outdated / Not yet verified.**

### Layer 1 — Distributed systems foundations: **systematically thin (the weakest layer)**

| Concept | Finding | Evidence |
|---|---|---|
| Single-primary + read-replica replication | Partially complete — Explained | `0.0`, `0.3`, cheatsheet 07; no quorum, no leader election, no multi-leader |
| Consistent hashing | **Missing** | zero occurrences in 338 files |
| Distributed transactions (2PC) | **Missing** | no occurrences |
| Sagas | Partially complete — Mentioned | Q-BR-7, mock-12, coding-7 SOLUTION only; no chapter/lab |
| Event-driven architecture | Partially complete — Explained, no lab | `0.3`, `diagrams/07`, case-study 04 |
| Queues / backpressure | Verified complete (Demonstrated) | lab x3 + `labs/code/server` admission control (tested) |
| Consistency models | Partially complete | strong-vs-eventual = one paragraph (`0.2`); deep treatment is interview-only (Q-BR-9 round2); "linearizability" never appears |
| Consensus (Raft/Paxos) | **Missing** | "raft"/"paxos" hits were false positives ("craft", "draft") |
| Batch vs stream | Partially complete — Explained, no stream lab | X.0, A.5, `diagrams/07` |
| Exactly-once semantics | Partially complete — Mentioned | Q-BR-2 framing only |

**Root cause:** Layer 1 lives in the interview bridge bank (`interview-prep/06-classical-bridge-questions.md` + round2 — the best Layer 1 content in the repo), not in chapters, labs, or diagrams. There is no distributed-systems track.

### Layer 2 — ML systems: **strong, one hole**

Feature stores, leakage, offline/online eval, shift types, feedback loops, monitoring: Verified complete (Demonstrated, several with tested modules). **Missing: continual learning / online-learning regime** (the retraining loop IS covered — A.7, shadow-and-promote — but the online-update regime appears only as a rejected tradeoff in mock-3). Model registry: **Outdated citation** (see §4).

### Layer 3 — LLM engineering: **strong, two holes**

Embeddings, vector search (FAISS IVF measured in lab a5), hybrid retrieval (Implemented+tested — RRF module), RAG chunking (measured in lab b3), context management, fine-tune-vs-RAG (numbers in lab b6), LLM evaluation (liar-injection module): Verified complete. **Missing: BPE/subword tokenization mechanics** (token *economics* covered in B.0/lab b1; the *algorithm* never explained). **Partially complete: reranking** (B.5 explains the two-stage; no lab implements a cross-encoder reranker). Quantization: Explained (cheatsheet 15), no lab — acceptable without GPUs, but the cheatsheet's "numbers from Lab x2" link is thin.

### Layer 4 — Agentic systems: **strong on loops/tools/security, one real hole**

Tool contracts (C.2 six-item contract + tested module), agent loops (tested), memory (measured), MCP (C.6b full chapter), idempotency, retries/circuit breakers, permissions (reversibility×cost grid), observability, multi-agent (lab c3 handoff): Verified complete. **Missing: durable execution / episode checkpointing / recovery** — exactly one sentence repo-wide (coding-7 SOLUTION), and **the COVERAGE_MATRIX marks it ✅ with citations that do not resolve** (highest false-confidence risk in the repo). Planning: Partially complete (loop-phase only; matrix citation half-wrong).

### Layer 5 — Production AI: **strong**

Model selection, cost monitoring (tested module), multi-tenancy, deployment patterns (explained), capacity estimation (24 drills): Verified complete. No dedicated rollout-mechanics lab — minor.

### Diagrams

Nine AI-stack diagrams exist, all good. **Missing: the entire Layer 1 classical core** — no replication/quorum, consistent hashing, 2PC/saga, consensus, or event-driven/CDC diagram; no durable-agent-state diagram.

## 4. Verified bugs to fix (Phase 13 targets)

1. **`docs/COVERAGE_MATRIX.md` line 29** — "Model registries ✅ | lab a6, Q-ML-8": both citations false (lab a6 has zero registry mentions; Q-ML-8 is a threshold question). Real coverage: X.0 section + `diagrams/01` → level is Mentioned.
2. **`docs/COVERAGE_MATRIX.md` line 68** — "Durable execution ✅ | Q-AG-13, mock 8": both false (Q-AG-13 is sandboxing; mock 8 has no durable content). Real level: Mentioned.
3. **`docs/COVERAGE_MATRIX.md` line 65** — "Planning ✅ | C.2, Q-AG-3": Q-AG-3 is "Tools That Hurt People"; the loop/planning content is in C.1. Citation half-wrong.
4. **`docs/PROGRESS.md` stale** — claims 38 chapters (actual 40); Track C lists 7 (C.6b missing); Module 0 lists 4 (0.4 missing).
5. **`labs/README.md`** — says "24 labs + 3 capstones"; actual is 25 + 3.
6. **`labs/code/server/run.py:72`** reads the private `semaphore._value` (works, but relies on CPython internals).
7. **Counting quirk (documented, not a bug):** `dataset_cards`/`field_notes` = 13 include each directory's README.md.

## 5. What this mission will build (prioritized by the 80/20 principle)

The audit says: **do not touch Layers 2/3/5 except where a verified hole exists; build Layer 1; fix the false-confidence rows first.** Concretely:

1. **Fix the three wrong COVERAGE_MATRIX citations + stale counts** (false confidence is worse than absence).
2. **New Track D — Distributed Systems Foundations** (`chapters/06-distributed-systems/`, IDs D.0–D.4): replication & quorums, consistent hashing & hot partitions, distributed transactions (2PC vs sagas), consensus (Raft by hand), streams & exactly-once. Concept lineage: DDIA 2e ch. 6/7/8/10/12 (concepts only; all explanations, examples, and diagrams original).
3. **Close the verified single-concept holes:** A.8 continual learning (DMLS ch. 9 lineage), B.9 tokenization mechanics (BPE from scratch), C.7 durable execution & checkpointing (ARE Part II lineage — concepts only).
4. **New labs with tested code modules:** `distkv` (consistent hashing + replication + quorum reads, the mission's "distributed key-value store" and "database replication simulator" targets), `durable_agent` (checkpoint/resume/recovery), plus a reranking lab reusing the tested hybrid_search module.
5. **Original diagrams 10–15:** replication/quorum, consistent hashing, 2PC-vs-saga, Raft, event-driven/CDC, durable agent state.
6. **Playground sims:** replication stale-reads, hot partitions, circuit breaker, agent retry/recovery (browser-only, tested logic).
7. **Interview layer:** a distributed-systems question bank + deck, mapped to the new chapters.
8. **Flagship capstone:** the durable enterprise knowledge assistant (Phase 10) — event-driven ingestion + hybrid search + reranking + agent tools + durable state + cost observability, as a minimal local implementation with tests.
9. **Website:** new track wired into the generator + roadmap; references page for the five books (optional further reading, no paywall required).

## 6. Decisions made without maintainer guidance

- New chapter IDs use a **new track directory** (`06-distributed-systems`) with `track: foundations`-style values — the validator's `TRACKS` set needs one addition (`distributed`), keeping all existing IDs stable (AGENTS.md rule 2).
- The five books appear as **optional further-reading references with verified metadata only** — no chapter text, no paraphrased sections, no copied exercises (AGENTS.md rule 6; mission Phase 2).
- Book TOC data and license findings are recorded in `research/source-registry.yaml` with verification dates, per the mission's registry requirements.
