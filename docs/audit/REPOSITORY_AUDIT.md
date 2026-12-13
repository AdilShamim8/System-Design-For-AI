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
- **No machine-readable content metadata:** all 38 chapters lack YAML frontmatter (no stable IDs, prerequisites, status, time estimates) — nothing can validate prerequisite graphs, generate counts, or feed the website from one source of truth. *Phase 2 fixes.*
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
