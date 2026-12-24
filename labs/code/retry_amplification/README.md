# retry_amplification — the retry storm's arithmetic

`timeout_retry` teaches single-call retry math; the *system-level*
amplification — how one failing dependency turns into a request storm
that buries it deeper — is the production gap this module measures.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Capacity-gated downstream** | 100 concurrent slots; excess waits; timeouts trigger retries — the loop | timeout_retry |
| **no_retry** | fail fast: 1 attempt, zero amplification | — |
| **naive_retry** | 3 immediate retries (the default SDK config too many systems ship) | the anti-pattern |
| **exp_backoff + jitter + budget** | backoff spreads retries in time; the 20% retry budget caps them (the SRE pattern) | timeout_retry's production tier |

## Run

```bash
python -m labs.code.retry_amplification.run
python -m pytest tests/test_retry_amplification.py -q
```

## Seeded results (2026-12-24, seed 20261224) — [measured]

Downstream degraded (50% of attempts fail), 500 offered requests:

| Policy | Attempts | Amplification | Retries | Success rate |
|---|---:|---:|---:|---:|
| no_retry | 500 | 1.0× | 0 | 47.8% |
| naive_retry | 898 | **1.8×** | 398 | **85.6%** |
| backoff+budget | 600 | 1.2× | **100 (exactly the cap)** | 57.2% |

**The reading — the honest three-way trade.** Naive immediate retries
buy the best success rate (85.6%) by sending 1.8× the offered load at
the exact moment the dependency can least absorb it — every failure
instantly becomes more attempts; that is the storm that buries a
recovering dependency. Backoff + the 20% budget contains the
amplification (1.2×, retries capped at exactly 100) but delivers only
57.2% — more requests give up having spent their budget. **Neither
policy dominates**: retries alone either pay the storm or shed the
success; the missing piece is stopping entirely — the `circuit_breaker`
module's job (its measured recovery completes this pattern). Fail-fast
at 47.8% is the floor that motivates all of it.

## Interview connections

- **Q-BR-3** (the reliability bank): "what's wrong with 3 immediate
  retries?" — the 1.8× row is the answer with arithmetic.
- **timeout_retry**: this is the system-level continuation — same
  mechanism, measured at the fleet instead of the call.
- **circuit_breaker**: the third leg — when retries (either flavor)
  stop paying, stop sending.

## Reproducibility

Seed fixed (20261224), stdlib only, <1s, no network. Discrete-event
simulation (service time 1 tick, deterministic jitter); results carry
`[measured]`. Artifact in
`docs/audit/artifacts/retry_amplification.json`.
