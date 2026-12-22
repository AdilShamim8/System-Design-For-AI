# circuit_breaker — X.2's failure isolation, measured

Makes runnable the pattern the production chapters keep referencing: a
flaky dependency should not translate into slow, user-visible failures.
The circuit breaker is the primitive; this module implements the
three-state machine and **measures what it buys**.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **CircuitBreaker** | CLOSED → OPEN on N consecutive failures; OPEN → HALF_OPEN after cooldown; HALF_OPEN → CLOSED on probe success / OPEN on probe failure | X.2, one-pager 09 |
| **The isolation simulation** | 60 calls against a dependency that goes: healthy (10) → failing burst (20) → healthy (30), bare vs breaker | X.2's "fail fast, isolate, recover" |

## Run

```bash
python -m labs.code.circuit_breaker.run
python -m pytest tests/test_circuit_breaker.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

| Mode | Attempted | Succeeded | User failures | Refused fast |
|---|---:|---:|---:|---:|
| bare | 60 | 40 | **20** | 0 |
| breaker | 32 | 26 | **6** | 28 |

**The reading.** The 20-call failure burst costs the bare loop 20
user-visible failures (each a slow timeout burn). The breaker trips after
5 consecutive failures, refuses 28 calls **fast** (no dependency attempt —
the "wasted spend" avoided), and its cooldown probe lands inside the
healthy window, closing the circuit with 26 successes. Final state:
`closed` — recovery is part of the contract, not an afterthought. The
trade the module also shows honestly: the breaker refused 4 calls that
*would have succeeded* early in recovery (attempted 32 vs bare's 60) —
failure isolation always costs some availability margin; that's the knob
`cooldown_ms` tunes.

## Interview connections

- **X.2** / one-pager 09: "when does the breaker's refused call count
  become the wrong trade?" — the table's 28 refused vs 4 lost successes.
- **Q-CC-12** (the failure-isolation bank question): answer with the
  bare/breaker delta, not the pattern name.
- **Mock 13**'s cascade curveball: this is the mechanism that stops a
  retry storm from becoming one.

## Reproducibility

Seed fixed (20261222), stdlib only, <1s, no network. Results carry
`[measured]`; `failure_threshold`/`cooldown_ms` are parameters, and the
module treats them as such (no claim that 5/300ms are universal — they're
this simulation's values).
