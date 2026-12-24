# Change Log


## [Mission] — 2026-12-24 final recovery + executable pass (17 commits)

**Baseline `06f3a23` (817) → `834` on remote main.** Phase Zero
(`docs/audit/RECOVERY_REPORT_2026-12-24.md`): sandbox recycled
between sessions; state re-established from the remote — clean tree,
0 unpushed/branches/stashes/PRs, CI green on HEAD, yesterday's 16
commits fully landed. Gap to the 1,000 milestone: **166 remain**
(honest number; the verified backlog supported 17 more today).

### Identity remediation (user directive)

All 828 remote commits now authored by AdilShamim8 — the sandbox's
`Z User` trail (51 commits across three missions, including today's)
was rewritten to the account identity, **tree hashes verified
byte-identical before the force-with-lease push** (only author/
committer fields changed, no content); zero Z User commits remain on
remote main; CI green on the rewritten HEAD (`3ef6da2`).

### Ten new executable modules (each: run() + tests + README + artifact)

`leader_election` (D.3's Raft runnable: leader dies → void → split
vote → up-to-date-log successor; stale-candidate wins 0, pinned) ·
`quantization` (int8: cos 0.9987 with tau 0.663 — similarity vs
ordering divergence; int4 cliff; clip trade both directions) ·
`message_queue` (no-DLQ never drains, 213 redeliveries; DLQ-3: full
13/13 recall, zero false positives) · `db_index` (real B-tree: point
lookup 3 nodes vs 10,000-row scan; 40% selectivity → 2.5× — the
planner's crossover) · `kv_cache` (710 → 130 prefill tokens, 2.1×
work, decode-equal accounting) · `event_ordering` (vector clock 0/0
exact vs lamport's 150 false-causal = exactly the concurrent count —
the theorem measured) · `tracing` (critical path re-routes through
ad_fetch when the cache lands — the masked-optimization story) ·
`capacity_estimator` (three product shapes, three binding
constraints) · `ann_vs_exact` (probe dial knee: 84% recall at half
scan) · `retry_amplification` (naive 1.8× storm buys 85.6% success;
budget caps amplification at 1.2×; neither dominates — the honest
three-way trade).

### Interview + experiments + curriculum wiring

coding-15..18 (DLQ policy, quantization gate, probe dial, second-turn
arithmetic — each names its REPRO module and pins the measured
numbers in rubrics; bank now 18) · experiment sheets 04-06 in the
9-field format, with limitations and REPRO commands · RUN lines
wired into D.3/B.0/B.2/X.4 (every module points back to its chapter;
no disconnected curriculum).

### Validation

Suite 194 → **275 tests** (81 new); validator green at every commit;
all 10 modules stdlib-only (per-import audit — no CI dependency
change); website built, 7/7 routes 200; stats snapshots synced (CI
drift check clean).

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
