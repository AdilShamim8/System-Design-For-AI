# Change Log


## [Mission] — 2026-12-23 recovery + executable pass (14 commits)

**Baseline `0a46db2` (801) → today.** First: the recovery analysis
(`docs/audit/RECOVERY_REPORT_2026-12-23.md`) — yesterday's 24-commit
mission fully landed and remote-verified; the shortfall vs 120 was
honest-backlog vs target (no-churn rules win), not neglect. One false
defect claim retracted in-report (rank-bm25 IS pinned; the recovery
env lacked the install).

### Seven new executable modules (each: run() + tests + README + artifact)

`cache_eviction` (scan breaks LRU 0.0075 vs guarded 0.0370) ·
`leaky_bucket` (shaping: burst 12→2, 106/158 dropped — the honest
cost) · `delivery_semantics` (naive 117 effects vs idempotent 91;
losses unfixable by consumers) · `dynamic_batching` (dynamic holds
static's throughput at 40% latency) · `model_routing` ($480→$105.92
for −6.2 quality; cascade==gating with visible difficulty) ·
`load_balancer` (round-robin 45-deep vs least-conn 3-deep, 15×;
rendezvous 13 vs modulo 27 moves on failure) · `distributed_lock`
(split-brain: 4 committed unfenced vs 2 blocked fenced).

### The experiment layer (`docs/experiments/`)

Three hypothesis-format sheets (question / hypothesis / config /
metrics / sample size / results / limitations / reproduction) + index;
p99 reported only where 300+ samples support it; every sheet states
simulation-vs-benchmark honestly.

### Interview + website + CI

coding-14 "The Lock That Lied" (incident diagnosis → fencing tokens →
the untestable-window answer, 5-dim rubric) · stats synced, site built,
7/7 routes 200 · CI step label fixed (15 → 194 tests) and per-import
dependency audit proving coverage.

Suite 141 → **194 tests**; validator green throughout; labs/code
21 → 28 modules; coding problems 13 → 14.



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
