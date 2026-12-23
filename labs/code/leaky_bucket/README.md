# leaky_bucket — traffic shaping, the complement to admission control

`rate_limiter` (yesterday's module) answers *"does this request get
in?"* — admission. The leaky bucket answers *"what does the consumer
see?"* — shaping: arrivals queue up to capacity, the bucket drains at
a constant rate, overflow drops. Production confuses the two constantly;
this module keeps the distinction measurable.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **LeakyBucket** | queue-and-drain shaping with a hard capacity bound; overflow DROPPED, never queued past capacity | 0.4, one-pager 09 |
| **Passthrough comparison** | the same arrival stream unshaped — the burst at full amplitude at the consumer | X.3's "queue depth is a latency decision" |

## Run

```bash
python -m labs.code.leaky_bucket.run
python -m pytest tests/test_leaky_bucket.py -q
```

## Seeded results (2026-12-23, seed 20261223) — [measured]

40 ticks of quiet (0-2/tick) + two burst windows (8-12/tick):

| Mode | Arrivals | Emitted | Dropped | Max burst at consumer |
|---|---:|---:|---:|---:|
| passthrough | 158 | 158 | 0 | **12** |
| shaped (cap 6, drain 2/tick) | 158 | 52 | **106** | **2** |

**The reading.** Shaping clamps what the consumer sees to the drain
rate — burst amplitude 12 → 2, a 6× smoothing — but at this overload
ratio it *costs* 106 of 158 arrivals dropped: smoothing under overload
**is** loss; the queue only delays the reckoning up to capacity. That
is the honest trade the module pins with numbers: shaping buys
downstream protection (the consumer never sees a burst) at the price
of throughput when input exceeds drain. Choosing it over admission
control is the product question — "refuse early" (rate limiter) vs
"smooth and drop the excess" (leaky bucket) vs "buffer and shed by
policy" (backpressure).

## Interview connections

- **0.4** / lab x2: "rate limiting vs shaping" — answer with the 12→2
  amplitude row and the 106-dropped honest cost.
- **Q-BR-4**: the three-way comparison above is the full answer.
- **X.3**'s backpressure family: this is the front-door sibling of
  `backpressure`'s whose-loss trade.

## Reproducibility

Seed fixed (20261223), stdlib only, <1s, no network. Results carry
`[measured]`; artifact in `docs/audit/artifacts/leaky_bucket.json`.
