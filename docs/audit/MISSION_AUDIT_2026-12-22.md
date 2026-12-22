# Mission Audit — 2026-12-22 executable-evidence pass

**Baseline:** `main` @ `ad09bcc3` (777 commits) · **Validator:** green ·
**Suite at baseline:** 50/50 (`rank_bm25` installed first) · **Mission
target:** executable labs + curriculum integrity + evidence-honest
experiments.

## Gaps found (all verified by inspection or failing run)

| # | Gap | Evidence | Fix |
|---|---|---|---|
| 1 | `## Q-AG-14` used twice ("Promoted" + "Pod Restart") — 74 bank headers but 73 unique | `grep -c` on round2 bank; C.7's ambiguous "14 through 16" ref | duplicate → Q-AG-17 (stable-ID rule: new content extends); C.7 refs Q-AG-17/15/16 explicitly |
| 2 | README carried pre-expansion counts (40/28/67/232 era; 83-question double-count) | README lines 26/56/58/88/119 vs `content-stats.json` | all counts → canonical stats |
| 3 | ROADMAP (27 labs / 38 chapters / 9 diagrams) + PROGRESS (32 labs=29+3, body lists 30) + AGENTS.md identity line (40/28/67/232) | diff vs stats | all reconciled to stats |
| 4 | PROGRESS.md missing 4 labs (c6, c7, b9; d1/d2 without links) | set-diff of tracker ids vs `labs/*/lab-*` dirs | all 30 labs listed; parity verified by script |
| 5 | `labs/code/README.md` module table listed 16 of 21 modules | count vs dirs | all 21 rows |
| 6 | `semantic_cache` (new module) used builtin `hash()` — "deterministic" claim was **false across interpreter restarts** (PYTHONHASHSEED); found live as a flaky test | flaky false-serve count 2→1 across processes | `hashlib.sha256`; numbers re-measured and README/tests recalibrated to the honest result (paraphrase sims >0.98 — tau cannot trim; reported plainly) |
| 7 | `labs/code` had 10 runnable modules; mission's priority list (drift, AB, semantic cache, embeddings, context, MCP, backpressure, idempotency, breaker, rate limit, retry/jitter) all existed only as chapter *reasoning* | chapter→module mapping audit | 12 new modules, each with run() + tests + README + artifact |

## What the mission added

- **12 executable modules** (11 concept modules + the shared
  `artifact_writer`), each: deterministic, seeded, stdlib-only, <2s,
  tested in CI, artifact to `docs/audit/artifacts/` with git SHA.
  Suite: 50 → **141 tests**, all green; validator green throughout.
- **Every module measures the trade it teaches** — no number without a
  REPRO: peeking 20.75% vs 0.25% false winners; idempotency 238/146/100;
  breaker 20→6 failures; backpressure same-completions/whose-loss;
  rate-limit 10-vs-5 edge admissions; jitter 40→9 recovery-slot load;
  MCP 5,025→567 token bounding; context 185→90 cost-per-fact.
- **Honest-labeling discipline**: two assumptions named in output and
  tests (context module's 75% survival + U-shape probe); semantic-cache
  trap collision documented as deliberate; embeddings' hash-collision
  retirement story recorded in-code; OOV limitation shown not hidden.

## Numbers vs claims (evidence rule compliance)

All module results carry `[measured]` with the module as REPRO or
`[heuristic]` where a field rule is quoted (PSI thresholds, tau
defaults). No new content claims a number without a tag. The four-tag
rule in `docs/STYLING.md` was followed on every new file; existing files
were not churned.

## Remaining limitations (honest)

- The 12 new modules' "simulations" are discrete-event models of the
  systems, not measurements of production services; they demonstrate
  *mechanism and direction*, labeled `[measured]` for the simulation
  itself (the artifact is the REPRO) — never presented as production
  numbers.
- Real-embedding OOV semantics (B.3's full claim) is outside a
  stdlib-only module; the embeddings README says exactly where the
  stand-in ends.
- The tokenizer/rerank/agent/server modules' existing behavior was not
  re-audited this round (pre-existing, already tested); only the map
  entries were added.
- Website + CI steps (bun build/smoke, stats sync) remain in this
  mission's plan at the time of this report's commit; see CHANGELOG for
  the final state.
