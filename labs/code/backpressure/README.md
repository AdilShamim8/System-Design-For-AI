# backpressure — the queue-shedding trade, measured

X.3's queue chapter and lab x3 teach the reasoning: a bounded queue with a
worker draining slower than arrivals must shed *something* — the design
question is **whose loss**. This module makes the two standard answers
runnable and measures the difference.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Bounded queue + fixed-rate worker** | the discrete-event core: capacity 20, drain 4/step, bursty arrivals (6-12/step) | lab x3 |
| **drop-tail** | the default: new arrivals rejected when full — victims never waited | X.3 |
| **drop-oldest (load shedding)** | evict the oldest waiter to admit fresh work — victims had invested wait | X.3's "fresh-work priority" |

## Run

```bash
python -m labs.code.backpressure.run
python -m pytest tests/test_backpressure.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

| Policy | Admitted | Completed | Dropped young | Dropped old | Mean wait |
|---|---:|---:|---:|---:|---:|
| drop-tail | 336 | 336 | 328 | 0 | 3.81 |
| drop-oldest | 664 | 336 | 0 | 328 | **1.72** |

**The reading.** Under a burst that exceeds the drain rate, both
policies complete the same 336 jobs — the trade is *who loses*, not *how
much survives*. Drop-tail's 328 victims are young (they never waited;
they were refused at the door). Drop-oldest's 328 victims are old (they
waited in the queue, then were evicted — their invested wait is wasted).
The survivor experience differs: drop-oldest's admitted jobs flow
through in roughly half the mean wait (1.72 vs 3.81) because the queue
never carries stale depth. The policy choice is a *product* call:
refuse-early (honest, client can retry) vs evict-waiters (fresher work,
but punishes patience). Neither is free — that's the backpressure lesson.

## Interview connections

- **Q-BR-2 / Q-BR-7** (the queue bank): answer "what breaks when the
  queue fills" with this table's young-vs-old victim split.
- **lab x3**'s backlog discussion: the 328-dropped figure under a burst
  is the "queue depth is a latency decision" evidence.
- **X.3**'s "push back, don't silently buffer": drop-tail IS the push
  back; drop-oldest is the alternative when freshness matters more.

## Reproducibility

Seed fixed (20261222), stdlib only (discrete-event loop, no simulation
framework), <1s, no network. Results carry `[measured]`.
