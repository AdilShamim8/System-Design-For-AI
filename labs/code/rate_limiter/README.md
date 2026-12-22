# rate_limiter — the four classic algorithms, one measured burst

The foundations chapters reference rate limiting as a primitive; the
algorithm choice is usually presented as trivia. This module makes the
choice **measurable**, because the differences are real behavior, not
implementation detail.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Fixed window** | cheapest; the boundary artifact (2× at window edges) | 0.4, lab x2 |
| **Sliding log** | exact; memory grows with request volume | 0.4 |
| **Token bucket** | smooth; controlled bursts up to bucket depth | 0.4, one-pager 09 |
| **Sliding window (two-window approx)** | the log's fairness without per-request memory | 0.4 |

## Run

```bash
python -m labs.code.rate_limiter.run
python -m pytest tests/test_rate_limiter.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

Setup: rate = 5/s; a client sends a 10-request burst at t=0.95
(straddling the 1-second window edge), then a steady 3/s stream. 23
requests total.

| Algorithm | Admitted | Rejected | Edge admissions | Max/second |
|---|---:|---:|---:|---:|
| FixedWindow | 21 | 2 | **10** | 5 |
| SlidingLog | 16 | 7 | 5 | 5 |
| TokenBucket | 18 | 5 | 5 | 5 |
| SlidingWindow | 17 | 6 | 5 | 5 |

**The reading.** The fixed window's boundary artifact, measured: all 10
burst requests straddling the edge are admitted — **2× the configured
rate** — because each window independently allows 5. The sliding log
rejects exactly (5 at the edge) at the cost of per-request memory. The
token bucket admits the burst up to capacity (5) and then refills at the
steady rate — it's the *intended* burst-tolerant behavior, not a bug.
The two-window approximation lands within 1 admission of the log's
exactness with O(1) memory. All four hold max/second at 5: the choice is
about edge behavior and memory, not steady-state throughput.

## Interview connections

- **0.4** / lab x2: "which limiter and why" — answer with the 10-vs-5
  edge table, not the algorithm names.
- **Q-BR-4** (the rate-limit bank question): the two-window trick is
  the "how do you get exactness without memory" answer.
- **X.2**'s backpressure family: the limiter is admission control at
  the front door; `backpressure` is what happens inside.

## Reproducibility

Seed fixed (20261222), stdlib only, <1s, no network. Results carry
`[measured]`; artifact written to `docs/audit/artifacts/rate_limiter.json`.
