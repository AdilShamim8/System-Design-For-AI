# Curriculum Gap Analysis — Round 7

**Baseline:** `d3d60c9` (744 commits, validator green, 41/41 tests, site live) · **Date:** 2026-12-17
**Inputs:** the round-6 research layer (`research/`), the book integration matrix (`docs/research/BOOK_INTEGRATION_MATRIX.md`), a fresh full-repo re-audit, and a structural study of nine successful OSS learning repos (see SOURCE_REGISTER §3).

## Verified baseline (re-confirmed this round, not trusted from prior reports)

49 chapters (5 tracks + cross-cutting + studio + Track D) · 32 labs · 9 tested code modules (41 tests) · 67+16 bank questions · 16 mocks · 12 coding problems · 252 flashcards / 11 decks · 18 cheatsheets · 15 diagram notes · 10 case studies · 12 field notes · 3 capstones (S.5 added round 6) · website live with 3 playground sims.

## Gap findings (the seven that matter)

| # | Gap | Evidence | Severity | Action this round |
|---|---|---|---|---|
| 1 | **Agent reliability is taught piecewise, not end-to-end** — retries, idempotency, approval gates, audit logs exist as separate lessons, but no lab walks the full incident→recovery arc | ARE's core contribution (incident response pipeline, governed autonomy) is the one book-area with no integrative exercise | HIGH | **Lab c7** (8-step recovery flow) — module + tests + lab |
| 2 | **Playground covers 3 of 10 target sims** — missing: replication lag, backpressure, vector similarity, agent retries, cache hit rate, capacity estimation, latency budgets | Mission Phase 10 list vs `PlaygroundViews.tsx` | HIGH | 7 new sims (this round) |
| 3 | **README is content-first, not beginner-first** — no "where do I start in 30 seconds", no role-based paths, no visible roadmap image | Structural study: roadmap.sh / developer-roadmap / ossu all lead with "start here + paths" | HIGH | README redesign + START_HERE |
| 4 | **No central reading library** — five books + papers scattered across `research/` and lesson footnotes | Mission Phase 12 | MED | docs/learn/READING_LIBRARY.md + website page |
| 5 | **Bank additions promised by chapters but unwritten** — C.7 cites Q-AG-14..16, A.8 cites Q-ML-15/16, B.9 cites Q-GEN questions | Round-6 report's honest list | MED | Written this round |
| 6 | **Schema evolution / encoding: explained nowhere** | DDIA ch.5 lineage, S.5's events need versioning rules | MED | Backlog (P1 in matrix) |
| 7 | **No mock for the S.5 capstone** — the flagship has a failure matrix but no graded mock | S.5's "PERFORM" references mock 18 | LOW | Backlog (P2 in matrix) |

## What is NOT a gap (audit discipline)

Layers 2/3/5 concepts are deep (verified round 6: 39/44 concepts at L4-5). Track D shipped complete. The reading of "audit existing labs before adding" was honored: lab c7 is the *only* new lab because it fills gap #1; no duplicate folders for the ten Phase-7 target projects (all ten already map to existing labs — see the mapping table in the final report).

## Beginner-experience walkthrough (the Phase-22 lens)

A first-time visitor lands on README → sees curriculum stats and a wall of links. Missing: (a) a 30-second "what is this", (b) an ordered first-week path, (c) "which track am I?", (d) what you'll *build* (the labs are the product — they're buried). All four fixed in the README + START_HERE redesign this round.
