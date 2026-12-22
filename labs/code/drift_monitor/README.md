# drift_monitor — data & concept drift, measurable

Makes runnable the drift detectors taught in **A.7** (the monitoring
chapter) and **X.1** (the observability chapter): PSI, KL divergence, and
a concept-drift degradation curve — the three things an ML system ships.

## What it implements

| Detector | What it answers | Where taught |
|---|---|---|
| **PSI** (Population Stability Index) | "Has this feature's live distribution moved away from training?" — fixed quantile bins from the reference, counts compared | A.7's watch/act thresholds (the `[heuristic]` 0.1 / 0.25 rule of thumb) |
| **KL divergence** | same question in information-theoretic units; smoothed so empty bins can't explode it | X.1 |
| **Rolling accuracy drift** | concept drift as an ops dashboard shows it: a frozen model scored day-by-day while the label relationship rotates underneath | A.7's "the model that got worse on Monday" story |

## Run

```bash
python -m labs.code.drift_monitor.run
python -m pytest tests/test_drift_monitor.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

| Scenario | PSI | KL |
|---|---:|---:|
| stable traffic | 0.0056 | 0.0028 |
| mean shift (+0.75σ) | 0.2452 | 0.1213 |
| variance ×1.5 | 0.2247 | 0.1046 |

Concept drift (frozen model, relationship turns at day 35):
accuracy 0.907 → 0.882 over 60 days. The curve is the artifact; the
"retrain on what?" decision is the interview question.

The bins come from the **reference** distribution only — the production
bug where edges move with the monitored data is called out in code and
pinned by a test (`test_bins_from_reference_only_outofrange_live_ok`:
wildly out-of-range live data must register as drift, not crash).

## Interview connections

- Q-ML-12 (the monitoring bank) grounds the watch/act thresholds.
- Mock 6's "Monday degradation" curveball is this module's third table.
- The A.7 chapter's story (model worse on Monday) is exactly the frozen
  model + rotating relationship — run the curve and point at the day.

## Reproducibility

Seed fixed (20261222), stdlib + numpy, <2s, no network. Results carry the
evidence tags per `docs/STYLING.md`: numbers are `[measured]` (this module
is the REPRO), thresholds are labeled `[heuristic]`.
