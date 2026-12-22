# ab_testing — the experimentation math, from scratch, honest

Makes runnable what **a8** (the recommendation lab's experiment section)
and **Q-ML-14** (the experimentation bank question) teach as reasoning:
sample-size math, peeking inflation, and the novelty effect — with the
numbers computed, not asserted.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Two-proportion sample size** | "How many per arm for this MDE?" — the z-test power calculation, in code | a8's power table, Q-ML-14 |
| **Peeking simulation** | "What does checking daily actually cost?" — 400 simulated fixed-horizon tests where the analyst stops on the first 'significant' day | mock 6's peeking curveball |
| **Novelty washout** | "Why did the lift vanish at launch?" — a simulated week-1 novelty bump that fades to the true zero lift | a8's hold-the-launch lesson |

## Run

```bash
python -m labs.code.ab_testing.run
python -m pytest tests/test_ab_testing.py -q
```

## Seeded results (2026-12-22, seed 20261222) — [measured]

- Sample size: 10% baseline, 2pp MDE → **3,843 per arm** (80% power,
  α=0.05); halve the MDE → 14,752 (the quadratic cost of precision).
- Peeking with **zero true lift**: peeking-stops = **20.75%** vs
  fixed-horizon false positives = 0.25% — an ~80× inflation, measured,
  over 400 trials. The "don't peek" lecture now has a number.
- Novelty: day-7 cumulative lift 0.0064 vs day-21's 0.0011 — the early
  readout overstates by ~6×, and the decay curve is why teams hold
  launches (the decay shape is an assumption of the simulation, labeled
  as such — the washout pattern is the point, not the exact decay).

## The honest-labeling detail

The simulation's novelty-decay shape is an *assumption*: the README and
the `run()` output both say so. What's `[measured]` is the inflation and
washout behavior under the seeded assumptions; what's `[heuristic]` is
the field's MDE/power norms. No number here is folklore presented as fact.

## Interview connections

- **Q-ML-14**: run the sample-size line, then say "derive it, don't
  remember it."
- **Mock 6** (the experimentation mock): the peeking number is the
  curveball answer with evidence.
- **a8**: the hold-the-launch call is the day-7-vs-day-21 table.

## Reproducibility

Seed fixed (20261222), stdlib only (the inverse normal CDF is Acklam's
rational approximation, inlined so no scipy dependency), <2s, no network.
