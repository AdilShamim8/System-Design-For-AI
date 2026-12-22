# Change Log


## [Mission] — 2026-12-22 executable-evidence pass (28 commits)

**Baseline `ad09bcc3` → `caae7f1`.** The mission's target was executable
labs + curriculum integrity + evidence-honest experiments. All three
landed; suite 50 → **141 tests**; validator green throughout; website
built and smoke-verified (7 routes, correct rendered counts).

### Curriculum integrity (the count-drift family, fixed at every layer)

- `## Q-AG-14` was used twice — the duplicate becomes Q-AG-17; C.7's
  ambiguous range reference now names Q-AG-17/15/16.
- README / ROADMAP / PROGRESS / AGENTS.md / four website page metadata
  descriptions all carried pre-expansion counts (40/28/67/232); now all
  derive from `content-stats.json` (site pages interpolate
  `CONTENT_STATS`).
- **The stats generator itself was wrong**: `labs` counted the 11
  `labs/code` companion modules → 44; now 33 (30 labs + 3 capstones).
- PROGRESS.md was missing 4 labs (c6, c7, b9; d1/d2 without links).

### 11 executable modules (each: run() + tests + README + git-SHA artifact)

`drift_monitor` (PSI 0.2452 on +0.75σ shift; frozen-model drift
0.907→0.882) · `ab_testing` (peeking 20.75% vs 0.25% false winners at
zero lift) · `semantic_cache` (trap pair at cosine 1.0: tau cannot
defend an intent flip) · `idempotency` (238/146/100 effects under
none/memory/durable) · `circuit_breaker` (20→6 user failures, 28 fast
refusals) · `backpressure` (same completions, whose-loss trade, wait
3.81→1.72) · `embeddings` (collision-free surface embedding; OOV = 0.008
noise, shown not hidden) · `rate_limiter` (fixed-window 10-vs-5 edge
admissions) · `timeout_retry` (backoff w/o jitter: 40 vs 9 recovery-slot
load) · `mcp_tools` (bounded 5,025→567 tokens; injection refused) ·
`context_engineering` (cost-per-fact 185→90; U-shape probe labeled
assumption).

### Found-along-the-way (honest defects, fixed)

- The semantic_cache module's "deterministic" claim was **false**:
  builtin `hash()` is PYTHONHASHSEED-salted per process → flaky test →
  `hashlib.sha256`, numbers re-measured, README reports the
  uncomfortable result plainly.
- labs/code/README.md listed 16 of 21 modules; now all 21.
- coding-13's SOLUTION grounding links: wrong depth + wrong chapter
  (caught by the validator's broken-link check).
- New `interview-prep/coding/coding-13-rate-limiter/` (13th screen)
  with 5-dimension rubric, grounded to the measured modules.

### Audit

`docs/audit/MISSION_AUDIT_2026-12-22.md` (7 gaps, evidence, fixes,
limitations); `docs/COVERAGE_MATRIX.md` round-7 section (each module
justified per the matrix's own rule).


All notable changes follow [Keep a Changelog](https://keepachangelog.com/) style; versions are course releases, not software semver.

## [Unreleased] — 2026-12 deep-audit round

### Added
- `docs/audit/` — benchmark research (10 repos, verified 2026-12-13), full repository audit, measurement artifacts with commit SHAs.
- `scripts/validate_content.py` — frontmatter schema, prerequisite graph + cycle detection, diagram paths, fences, links, count checks; `docs/content-stats.json` as the single source of truth for every count.
- `labs/code/` — five executable flagship modules (recommender, hybrid search + RRF, RAG eval with the confident-liar injection, agent loop with budgets/gates/recovery, serving + load test) + `tests/` (15 tests) + measured artifacts.
- `case-studies/` — ten original build-oriented reference architectures with APIs, data models, budgets, and deployment.
- Chapters: `0.4` (networks, APIs, the request), `C.6b` (MCP as infrastructure); cheatsheet 15 (quantization and serving); sandboxing and permissions deep dive; REPRO blocks in five flagship labs.
- CI: content-integrity v2 (validator + tests + stats-drift, least-privilege, weekly rot sweep) and website-build (bun, build, smoke test).
- Website: stats bar reads the generated snapshot from `content-stats.json`; skip-to-content link; mobile-menu aria attributes; missing `use-toast` restored (the build was broken).

### Fixed
- Website build: nonexistent `@/hooks/use-toast`, missing `public/` directory.
- Stale counts (PHILOSOPHY.md tree, study plans, README mocks badge 8 to 16).
- Seven chapter `primary_diagram` paths pointed at a nonexistent `assets/diagrams/` tree; now the real `diagrams/` library.
- npm/bun runtime inconsistency across docs.

### Changed
- README: intent-based navigation table; case studies and runnable modules wired in.
- STYLING: the evidence-claims rule (measured/observed/heuristic/illustrative tags) and the no-churn rule.
- SECURITY.md: scope now covers executable modules, website, CI.

## Earlier rounds

- 2026 interview-selection expansion (rounds 1-5): banks to 67 questions, 16 mocks, 12 coding problems, 232 cards in 10 decks, 15 cheatsheets, one-pagers, whiteboard templates, process templates 19-22, manager screens, rapid-fire bank.
- 2026 curriculum buildout: 40 chapters, 28 labs, 12 field notes, 13 dataset cards, 9 diagram notes, the website.
