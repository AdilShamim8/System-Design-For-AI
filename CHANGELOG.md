# Change Log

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
