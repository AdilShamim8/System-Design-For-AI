# distributed_lock — TTL leases, split-brain, and the fencing fix, measured

Lab d2 and the D.4 log chapter reference distributed locks; the
mechanisms get paragraphs. This module runs the TTL-lease model
(Redis/etcd-style), produces the split-brain scenario it admits, and
measures the fencing-token defense.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **LeaseLock** | TTL leases with monotonic fencing tokens | lab d2, D.4 |
| **The split-brain scenario** | a stalled holder whose lease silently expires + a re-grant: *both* nodes believe they own the lock | D.4's "the lock that lied" |
| **FencedStore** | the downstream defense: writes carry tokens; stale tokens rejected | the Kleppmann fencing pattern |

## Run

```bash
python -m labs.code.distributed_lock.run
python -m pytest tests/test_distributed_lock.py -q
```

## Seeded results (2026-12-23, seed 20261223) — [measured]

40 episodes, TTL 10 ticks, stalls of 6/8/15/18 (the longer half
exceeds TTL — the expiry hazard), B attempting acquisition exactly at
TTL:

| Mode | Split-brain windows | Double-writes | Blocked | Committed |
|---|---:|---:|---:|---:|
| unfenced | 2 | 4 | 0 | **4** |
| fenced | 2 | 4 | **2** | 2 |

**The reading.** The lease admits split-brain by design: when A stalls
past TTL (17 of 40 episodes were stale holds), B is *correctly*
granted the lease at TTL — and A, still mid-work, still believes it
holds it. Both write. Without fencing, all 4 double-writes commit —
including 2 writes under a *stale claim*: that is corruption with a
valid-looking paper trail. With fencing tokens, B's write carries the
higher token and commits; A's late write carries the stale token and
is **rejected downstream** — blocked 2, committed 2. The defense moves
to the *resource*: the lock service cannot prevent split-brain (it
cannot know A stalled); the store can refuse to honor the stale claim.
That is the whole fencing lesson with counts: **the lock is a hint;
the token is the contract.**

## Interview connections

- **lab d2** / D-track: "what breaks with TTL locks" — answer with the
  4-committed row, not "use fencing" as trivia.
- **Q-BR-8** (the distributed bank): the hint-vs-contract line is the
  kernel answer.
- **D.4**'s log-as-truth: the fencing token is exactly the log's
  monotonic ordering applied to lock grants.

## Reproducibility

Seed fixed (20261223), stdlib only, <1s, no network. The TTL-lease
model is the stated choice. Results carry `[measured]`; artifact in
`docs/audit/artifacts/distributed_lock.json`.
