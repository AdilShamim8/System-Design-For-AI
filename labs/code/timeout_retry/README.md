# timeout_retry — the jitter case, measured: backoff without jitter still synchronizes

X.2's retry discipline says "exponential backoff **and jitter**." This
module measures *why jitter is not optional* — the part usually taught as
a rule and rarely demonstrated.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Retry simulation** | 40 concurrent clients retry a dependency that recovers at a known slot | X.2, field-notes FN-02 |
| **Fixed retry** | the degenerate baseline: the herd never de-synchronizes | — |
| **Aligned backoff** | exponential 1-2-4-8 delays, NO jitter: ladders align | X.2 |
| **Full jitter** | delay uniform in [0, 2^k] | X.2, one-pager 09 |

## Run

```bash
python -m labs.code.timeout_retry.run
python -m pytest tests/test_timeout_retry.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

40 clients; dependency recovers at slot 3:

| Policy | Total attempts | Load at recovery slot 3 | Last client success |
|---|---:|---:|---:|
| fixed | 160 | **40** (whole herd) | 3 |
| backoff (no jitter) | 120 | **40** (still the whole herd) | 3 |
| backoff + full jitter | 181 | **9** | 15 |

**The reading.** Backoff without jitter still synchronizes: every
client's 1-2-4 ladder lands in the same slots, so when the dependency
recovers, all 40 hit it *simultaneously* (load 40 in the recovery slot,
identical to fixed retry — the ladders align, which is the whole point
the rule encodes). Full jitter drops the recovery-slot load to 9 of 40
and spreads first-successes across slots 3-15. The honest cost, also
measured: jitter *trades tail latency* — the slowest client now succeeds
at slot 15 instead of 3 (some clients draw long delays), and total
attempts rise to 181. De-synchronization is not free; it's a trade with
a measured direction: recovery-slot load collapses, tail stretches.

## Interview connections

- **X.2** / Q-CC-11 (the retry bank question): answer with the
  40/40/9 recovery-slot table, not "add jitter."
- **FN-02** (the retry-storm field note): the 40-slot pile-on is the
  storm's anatomy.
- **Mock 13**'s cascade: jitter is what makes retry-storms survivable —
  run this beside `circuit_breaker` for the full isolation story.

## Reproducibility

Seed fixed (20261222), stdlib only, <1s, no network. Results carry
`[measured]`; artifact in `docs/audit/artifacts/timeout_retry.json`.
