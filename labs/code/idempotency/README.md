# idempotency — C.7's exactly-once effect accounting, measured

Makes runnable the durable-execution chapter's core contract: "every side
effect carries `episode:step` as its idempotency key." Q-AG-17 (the pod
restart mid-episode) answers this narratively; this module supplies the
**numbers** behind the narration.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **EffectLedger** | the mechanism: key → committed effect; duplicates suppressed | C.7, `labs/code/durable_agent` |
| **Retry-storm simulation** | 100 episodes × crash-retry loops under three strategies | Q-AG-17's "what re-executes, what replays" |

The three strategies, one measurement each:

1. **none** — no idempotency key: retries re-execute freely.
2. **memory** — key + in-process ledger: duplicates suppressed *within a
   process*, but the simulated restart wipes the ledger and the retry
   re-executes.
3. **durable** — key + ledger that survives restarts: exactly-once
   *effect*.

## Run

```bash
python -m labs.code.idempotency.run
python -m pytest tests/test_idempotency.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

| Strategy | Requests | Intended | Landed | Duplicates | Net effects |
|---|---:|---:|---:|---:|---:|
| none | 400 | 100 | 100 | 138 | **238** |
| memory | 400 | 100 | 146 | 0 | 146 |
| durable | 400 | 100 | **100** | 0 | **100** |

**The reading.** 400 requests, 100 intended sends. Without a key, 138
duplicate effects land (the bill the user never agreed to — the "3 LLM
calls + 1 resumed = 4, not 7" logic in Q-AG-17, in units of *duplicate
sends avoided*). The in-memory ledger suppresses 254 duplicate attempts
but leaks 46 extra effects across the simulated restarts — a *process
boundary*, not a correctness boundary. The durable ledger lands exactly
100: exactly-once **effect** (not "exactly-once request" — requests
still retry; the ledger decides which attempts commit).

## Interview connections

- **Q-AG-17** (the pod restart): run this, then narrate the recovery with
  the 238→146→100 table in hand.
- **Q-AG-16** (what durability does NOT fix): the ledger guarantees
  *effect* integrity — decision quality still comes from evals.
- **C.7**'s "intent logged before acting" is the ledger's `execute()`.

## Reproducibility

Seed fixed (20261222), stdlib only, <1s, no network. Results carry
`[measured]` with this module as the REPRO.
