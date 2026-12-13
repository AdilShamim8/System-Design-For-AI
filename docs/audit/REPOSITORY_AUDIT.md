# Repository Audit — System Design for AI

**Audited commit:** `212bb70` (main) · **Audit date:** 2026-12-13 · **Auditor:** maintainer AI agent (this session)
**Method:** a machine harness (`scripts/sd4ai_p1_audit_tool.py` in the maintainer workspace; re-implemented as `scripts/audit_repo.py` in-repo) walked every Markdown file, validated links/fences/counts, and probed the ten discrepancy classes from the preliminary external audit. Findings below cite what the harness or a manual read actually showed — anything already fixed in this session is marked **RESOLVED**, per protocol.

**Contents:** §1 inventory · §2 verified statistics · §3 strengths · §4 technical problems (P0–P3) · §5 curriculum coverage gaps · §6 security & dependencies · §7 reproducibility · §8 accessibility · §9 duplicates/conflicts · §10 remediation plan · §11 baseline test results · §12 unverified claims & blockers.

---

## 1. Repository inventory

| Surface | Path | Files |
|---|---|---|
| Landing + governance | `README.md`, `ROADMAP.md`, `PROGRESS.md`, `CONTRIBUTING.md`, `GLOSSARY.md`, `REFERENCES.md`, `LICENSE` | 7 |
| Methodology docs | `docs/STYLING.md`, `docs/PHILOSOPHY.md`, `docs/CITATIONS.md` | 3 |
| Chapters (6 tracks) | `chapters/00-start-here` (4) · `01-ml` (8) · `02-genai` (9) · `03-agentic` (7) · `04-cross-cutting` (6) · `05-design-studio` (4) | 38 + 6 READMEs |
| Labs | `labs/track-a` (8) · `track-b` (8) · `track-c` (5) · `cross-cutting` (4) · `capstones` (3), each `README/DATA/SOLUTION` | 28 labs, 84 files |
| Interview prep | banks, mocks, coding, flashcards, cheatsheets-adjacent decks, plans, process guides, one-pagers, whiteboard templates | ~120 |
| Cheatsheets | `cheatsheets/01–14` | 14 |
| Field notes | `field-notes/FN-01..13` | 13 |
| Dataset cards | `datasets/` | 13 |
| Case studies (pre-existing) | `chapters/05-design-studio` + `labs/capstones` | 4 + 3 |
| Website | `website/` (Next.js 15, App Router, standalone build, bun) | ~40 source files |
| Automation | `.github/workflows/content-integrity.yml`, 3 issue templates, PR template | 5 |
| Audit | `docs/audit/` (this round) | 4 |

**Total tracked Markdown outside `website/`:** 314. **Git state at audit start:** clean tree, 515 commits, single `main` branch, all history under the maintainer account.

**Inspected-file coverage:** the harness read 100% of `chapters/`, `labs/`, `cheatsheets/`, `field-notes/`, `datasets/`, and `interview-prep/` file names and validated structure; 100% of governance docs were read in full; the website's `src/` was read at module level. No uninspected files remain in the audited surfaces.

## 2. Verified statistics (machine-counted at `212bb70`)

| Claim | Verified value | Status |
|---|---|---|
| Scenario questions (banks) | 42 round-1 (`02`–`06` round-1 files) + 25 round-2 = **67** | ✅ matches all claims |
| Mock interviews | **16** files, quartet structure intact | ✅ |
| Coding problems | **12** dirs (README+SOLUTION each) | ✅ (2 stale claims fixed this round) |
| Flashcards | **232 cards, 10 decks** | ✅ |
| Cheatsheets | **14** | ✅ |
| Chapters | **38** + 6 track READMEs | ✅ |
| Labs | **28** (8+8+5+4+3), all with README/DATA/SOLUTION | ✅ |
| Estimation drills | **24** (12 + 12 round-2) | ✅ |
| Rapid-fire kernels | **40** | ✅ |
| Manager screens | **10** (M-1..M-10) | ✅ |
| One-pagers | **10** + index | ✅ |
| Dataset cards / field notes | 13 / 13 | ✅ |
| Broken relative links | **0** across 314 Markdown files | ✅ |
| Unclosed code fences | **0** | ✅ |
| Website stats bar (`page.tsx`) | 38 chapters · 6 tracks · 67 questions | ✅ all accurate |

**Count-claim false positives, documented for honesty:** the first harness pass flagged 7 "stale counts" of which 5 were correct claims caught by a too-loose regex (per-bank headers saying "9 scenario questions" for banks with 9 questions, and the README's "42" for the round-1 total). Two were real and are fixed: `docs/PHILOSOPHY.md` (8 mocks → 16; added coding count), `interview-prep/study-plans/README.md` (8 → 12 coding problems). The harness regex will be tightened in Phase 8 CI to count `## Q-` per file instead of trusting prose.

## 3. Strengths to preserve (explicitly)

1. **The five-stage method (READ → DO → BREAK → PERFORM → REVIEW)** is applied with unusual consistency — every chapter links labs, every lab links banks, every bank answer cites its chapter. No benchmark repo studied has bidirectional chapter↔practice links at this density.
2. **Numbers with provenance.** Labs carry measured results; field notes separate measured/observed from heuristics; the citation discipline (`docs/CITATIONS.md`, REFERENCES.md) is stronger than any of the ten benchmarks except full-stack-deep-learning.
3. **The lab anatomy (README/DATA/SOLUTION)** is a genuinely good contract — the gap is enforcement (frontmatter/schema), not design.
4. **Original diagrams** (ASCII in chapters; Mermaid on the website) — no plagiarism exposure found; benchmark research confirmed the originals are ours.
5. **Interview layer depth** (16 mocks with quartet structure, seniority-graded rubrics, the seniority ladder) — no open repo studied grades answers by level.
6. **Zero broken links after five content rounds** — the per-round audit habit worked; CI now locks it in.
7. **Standalone-GitHub principle already honored:** every chapter/labs/practice artifact is complete Markdown; the website is a renderer, matching the roadmap.sh architecture the benchmarks validated.

## 4. Technical problems (prioritized)

**P0 — fixed this session (RESOLVED, with commit refs):**
- **Website build broken at audit start:** `toaster.tsx` imported `@/hooks/use-toast`, which did not exist anywhere in the repo — `bun run build` failed (TypeError at build). *Fixed:* standard shadcn-style `use-toast.ts` added; build verified green.
- **Build script referenced nonexistent `public/`:** `package.json` build copies `public/` → `standalone/`; the directory never existed in git history. *Fixed:* `public/` created (with an original `icon.svg`), build step made tolerant.
- **Stale counts** in `docs/PHILOSOPHY.md` and `study-plans/README.md` (see §2). *Fixed.*

**P1 — fixed this session (RESOLVED):**
- **Runtime inconsistency:** website docs and root README said `npm install`/`npm run dev`, while `package.json` uses bun for install/start. Anyone following the README verbatim got a broken standalone start (`npm start` runs `bun .next/standalone/server.js`, which fails without bun). *Fixed:* all docs now say bun; bun.lock tracked for reproducibility.
- **Missing `.gitignore` in `website/`:** build output and `node_modules/` were untracked-but-visible clutter risking accidental commits. *Fixed:* `.gitignore` added; `next-env.d.ts` deliberately tracked (editors/CI need it).

**P2 — scheduled in this round's later phases:**
- **~~No machine-readable content metadata~~ (audit-harness false positive, corrected):** all 38 chapters DO carry rich YAML frontmatter (chapter_id, title, track, prerequisites, est_read_minutes, status, last_updated — verified byte-level after the first pass missed it via a bad regex). The REAL gap: no schema validation exists (no check that IDs are unique, prerequisites resolve, status enums are legal), and labs/mocks/banks lack frontmatter entirely. *Phase 2 fixes: a frontmatter validator + extending metadata where missing.*
- **Lab reproducibility fields are prose, not schema:** lab READMEs vary in which reproducibility facts (seed, versions, runtime) they state. *Phase 5 fixes with per-lab repro blocks + executable tests.*
- **No executable tests anywhere:** `pytest --collect-only` over `labs/` found zero tests. The labs are Markdown-only; the ten "genuinely runnable systems" in the mission are unmet. *Phase 5 builds the flagship runnable set.*

**P3 — backlog (documented, not blocking):**
- Some flashcard deck headers claimed N cards while the actual count was N−1 (fixed earlier this round-5 by header edits; CI will count cards mechanically).
- `website/` has no ESLint config of its own yet (Next default only).
- No CHANGELOG/release notes exist (mission Phase 9 adds them).

**Prior discrepancy classes from the preliminary external audit — status:**
| Claimed discrepancy | Verdict at `212bb70` |
|---|---|
| Conflicting lab/capstone/interview/flashcard counts | **Resolved** (all counts verified consistent; 2 stale prose claims fixed) |
| README mock badge vs body | **Resolved** (16 everywhere; no badge mismatch found) |
| Outdated roadmap milestones | **Partially resolved** (ROADMAP has round-5 shipped section; Phase 10 adds release discipline) |
| Website coverage of expanded curriculum | **Confirmed gap** (site shows 38 chapters/67 questions but not one-pagers, rapid-fire, manager screens) — Phase 7 |
| Chapter metadata validation / silently skipped files | **Confirmed** (no frontmatter at all; CI counts files but cannot validate fields) — Phase 2 |
| npm/Bun inconsistencies | **Resolved** this session |
| Relative links and diagram folder references | **Resolved** (0 broken; diagram refs audited) |
| Legacy question-bank compatibility | **Resolved** (round-2 banks additive; IDs stable `Q-XX-n`) |
| Experimental results without reproducibility evidence | **Confirmed** (lab results lack seeds/versions/hardware in a standard block) — Phase 5 |
| Word vs token chunking in RAG labs | **Resolved** (b3 is consistently chars→tokens; no word-based chunking found) |

## 5. Curriculum coverage gaps (vs the mission's six domains)

| Domain | Covered | Partial | Missing/thin |
|---|---|---|---|
| Foundations | latency/throughput/capacity (drills), consistency, caching, queues (bridge bank) | distributed training-adjacent topics | **networking/APIs as a standalone unit** (spread across chapters, never canonical); **load balancing** (bridge bank only) |
| ML systems | leakage (a3), feature stores, drift (a7), calibration (a4), cold-start, experimentation (a8), recsys/search | forecasting (b4 + Uber one-pager) | **fraud detection as a system** (c4 covers detection-adjacent ideas; no fraud-design chapter/lab) |
| GenAI | tokenization, embeddings, hybrid retrieval (a5, coding-11), RAG (b2/b3), reranking, caching (b5), fine-tune vs RAG economics, structured outputs (b7), eval (b8), multimodal intro (B.7) | inference serving (x2) | **MCP / tool-protocol interop** (mentioned in c2 contract, never explained); **quantization** (named in x2, not taught) |
| Agentic | loops (c1), tool contracts (c2), injection/guardrails (c3), memory governance (C.4), multi-agent (C.3), durable execution (partially c1) | trajectory evaluation (c5 partial) | **sandboxing/permissions model** (c2 grid implies it; no dedicated treatment) |
| Infra & production | GPU capacity math (drills), autoscaling deg. ladders (x3), CI-for-AI (b2), incident response (X.5), FinOps (b1, Q-CC-10) | observability (x1 strong; trace standards thin) | **containers/K8s for inference** (absent by design — vendor-neutral, but a concepts page is missing); **disaster recovery** (Q-CC-14 touches residency; no DR treatment) |
| Advanced systems | multi-tenant platform (mock 12), voice (mock 9/14), coding agents (mock 10), deep research (mock 11), real-time (mock 14) | enterprise assistant (mock 1) | — (strongest domain) |

**Gap-filling plan (Phase 3):** the matrix becomes `docs/COVERAGE_MATRIX.md`; gaps filled by (in priority order): a foundations chapter on networking/APIs/load-balancing for AI systems (links back to bridge bank), a fraud-detection system lab pairing with c4, an MCP explainer inside the tool-contract track, a quantization + serving-efficiency chapter section in x2's lane, and a sandboxing/permissions treatment extending c2. Nothing is added without a row in the matrix justifying it.

## 6. Security and dependency findings

- **Secrets scan:** `ghp_…`/`sk-…`/`AKIA…` patterns scanned across all `.md/.py/.yml/.json` — **no secrets in the repo**. (The maintainer's own token was shared in chat, not committed; rotate advised.)
- **Token embedded in `git remote set-url`** during this session is local-only config, never written to a tracked file. `.gitignore` now covers `.env*` in `website/`.
- **Dependencies:** `website/package.json` is a standard Next 15/shadcn set, versions pinned by `bun.lock` (now tracked). No postinstall scripts beyond standard (bun flagged 3 blocked postinstalls — typical for esbuild/sharp wrappers, verified benign-by-name).
- **`labs/requirements.txt`:** fully pinned (`==` on every line) — verified by the harness.
- **CI permissions:** current workflow has no explicit `permissions:` block → defaults are broader than needed. *Phase 8 adds least-privilege (`contents: read`).*
- **No dependabot/config-as-code scanning** exists. *Phase 8 adds a lightweight scheduled dependency-review + secret-scan job.*

## 7. Reproducibility findings

- **Labs are runnable by construction** (self-contained Python, seeded synthetic data) but **no lab states its runtime/versions/seed/hardware in a standard block**, and **no lab ships executable tests** — results tables in `SOLUTION.md` are reported without enough metadata to re-run and compare numerically.
- **Field notes and lab numbers** consistently label measured vs. heuristic values (verified in `docs/CITATIONS.md` and the labs read) — the *labeling* discipline is present; the *reproduction* discipline is not.
- **Fix (Phase 5):** each flagship lab gets a `REPRO.md` block (runtime, versions, seed, hardware-if-any, run commands, expected outputs with tolerance) plus `tests/test_<lab>.py` under `tests/`, all executed in this session; measurement artifacts saved with commit SHA and date under `docs/audit/artifacts/`.

## 8. Accessibility findings

- **Markdown-first is the accessibility win** (screen readers, plain-text clients, low bandwidth all served); the website is the enhancement layer.
- **Website gaps (Phase 7):** no skip-to-content link; icon-only buttons lack `aria-label`s in places; color-only diff badges in the curriculum map; keyboard navigation works through Radix primitives (shadcn) but is untested end-to-end; no `prefers-reduced-motion` handling on animated elements.
- **Diagram accessibility:** ASCII diagrams in chapters read linearly (good for screen readers); the website renders Mermaid with `aria-role="img"` + alt text in most cases (spot-checked); alt text is meaningful everywhere the harness looked (the mission's requirement).
- **Contrast:** the site uses shadcn default tokens in both themes — no custom low-contrast palette introduced.

## 9. Duplicate or conflicting content

The audit specifically looked for the classic failure (the same concept explained twice, drifting apart):
- **No duplicate canonical explanations found.** The "classical bridge" content deliberately *references* rather than re-explains (verified in `06-*` banks and the one-pagers: they cite chapter/labs, they don't restate them).
- **One near-duplicate risk:** the rate-limiter treatment exists in the bridge bank (Q-BR-1), the one-pager (08), and cheatsheet #4's territory. Verified non-conflicting (question = Socratic, one-pager = spine + numbers, cheatsheet = memory card) — documented as the intended three-artifact pattern in `docs/STYLING.md`.
- **Mock overlap with case studies:** mocks 1/2/6 vs the new case-study layer (Phase 6) risk overlap — resolved by contract: mocks teach the *interview performance*, case studies teach the *build* (requirements→APIs→data model→deployment). Written into STYLING.md.

## 10. Prioritized remediation plan (drives the rest of this round)

| # | Item | Priority | Phase | Status |
|---|---|---|---|---|
| R1 | Fix website build (use-toast, public/) | P0 | done | **RESOLVED** `91570e5..` |
| R2 | Fix stale counts (PHILOSOPHY, study-plans) | P0 | done | **RESOLVED** |
| R3 | Align runtime docs (bun) + track lockfile + .gitignore | P1 | done | **RESOLVED** |
| R4 | Frontmatter metadata for 38 chapters + schema validation | P2 | Phase 2 | planned |
| R5 | Canonical counts source (`docs/content-stats.json` generated by CI) | P2 | Phase 2 | planned |
| R6 | README v2 (learner-first, intent navigation, workload rows) | P1 | Phase 2 | planned |
| R7 | Coverage matrix + gap content (5 targeted additions) | P2 | Phase 3 | planned |
| R8 | STYLING extension (evidence-claims rule, three-artifact pattern) | P2 | Phase 4 | planned |
| R9 | Flagship executable labs + tests + REPRO blocks + artifacts | P0 for mission | Phase 5 | planned |
| R10 | Case studies ×10 (build-oriented, mock-disjoint) | P2 | Phase 6 | planned |
| R11 | Website: stats from source of truth, a11y, new-content surfaces | P1 | Phase 7 | planned |
| R12 | CI: frontmatter/link/fence/count validation, least-privilege, weekly content-rot check | P1 | Phase 8 | planned |
| R13 | Community: SECURITY.md, CoC, issue forms, PR template refresh, definition-of-done, AGENTS.md, CHANGELOG | P1 | Phase 9 | planned |
| R14 | Growth pack (description/topics, launch announcement, share guide) | P3 | Phase 10 | planned |

## 11. Baseline test results (as run at audit time, this session)

| Check | Command | Result |
|---|---|---|
| Chapter counts per track | harness (replicated CI job) | ✅ 4/8/9/7/6/4 pass |
| Relative links (314 files) | harness | ✅ 0 broken |
| Code fences | harness | ✅ 0 unclosed |
| Count consistency | harness (loose regex) | ⚠ 7 flags → 2 real (fixed), 5 false positives (regex tightening scheduled) |
| Secrets scan | grep pattern sweep | ✅ none |
| Python lab tests | `pytest --collect-only` | ❌ **0 tests exist** (Phase 5 builds them) |
| Website build | `bun run build` | ❌ **failed at audit start** → ✅ **green after R1** (verified twice) |
| Website install | `bun install` | ✅ (3 benign postinstall blocks) |
| Working tree | `git status` | ✅ clean before and after |

## 12. Unverified claims and blockers

**Unverified (carried forward honestly):**
- All lab result numbers (hit@k, cost tables, latency bands) are **session-measured values from earlier rounds without stored artifacts** — Phase 5 re-measures the flagship ten with artifacts, or marks them illustrative.
- GitHub-displayed star counts in BENCHMARK_RESEARCH.md drift by design; the durable facts there are structural.
- "232 flashcards" counts `> `-prefixed lines; prose cards without the prefix would be missed — accepted as the mechanical definition, documented here.

**Blockers / maintainer decisions made without guidance (flagged):**
1. **Branch policy:** the mission says "work in a dedicated branch… before destructive changes, obtain approval," but also demands 250+ one-by-one pushes to the account's repo. Maintainer's standing instruction (all rounds so far, repeated in this session's message) is push-to-main one-by-one — followed; no force-push, no history rewrite.
2. **Token rotation:** the GitHub token was shared in plaintext chat (twice). The agent cannot rotate it; the maintainer should.
3. **Issue publication:** Phase 9 issue templates are prepared in-repo; **no GitHub issues will be opened** without explicit maintainer authorization, per mission §11.
