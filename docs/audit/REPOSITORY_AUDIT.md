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
