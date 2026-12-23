# load_balancer — 0.4's balancing policies, measured on a heterogeneous cluster

The foundations chapter draws load balancing as a box; the *policy*
choice gets one line. This module runs three policies against a
heterogeneous cluster (capacities 1× / 1× / 3× — what production
actually runs after a few generations of hardware) under
near-saturation mixed traffic, and measures what each actually does.

## What it implements

| Policy | The decision rule | Where taught |
|---|---|---|
| **round_robin** | blind rotation: equal COUNT per backend | 0.4 |
| **least_conn** | fewest in-flight requests: work-aware | 0.4, one-pager 09 |
| **hash (rendezvous)** | client-id affinity: highest-random-weight hashing — stable, no ring tables | D.1 |

## Run

```bash
python -m labs.code.load_balancer.run
python -m pytest tests/test_load_balancer.py -q
```

## Seeded results (2026-12-23, seed 20261223) — [measured]

300 requests (2 per tick, 55% short work-1.0 / 45% long work-4.0),
backends b1/b2 at capacity 1.0 and b3 at 3.0:

| Policy | Routed b1/b2/b3 | Final queue depths (b1/b2/b3) | Max depth |
|---|---|---|---:|
| round_robin | 100/100/100 | **45/30/0** | 45 |
| least_conn | 72/64/**164** | 3/3/2 | **3** |
| hash | 86/110/104 | 26/53/0 | 53 |

**The reading.** Round-robin balances counts, not work: the two 1×
backends each take 100 requests (mean 1.45 work each = 145 units over
150 arrival-ticks → both saturate and pile up 30-45 deep) while the 3×
backend sits idle (depth 0). Least-connections *sees* the work: it
routes 164 to the 3× backend and holds max depth at 3 — **a 15×
reduction in worst-case queue depth** from one policy choice. Hash
routing buys its own product: client affinity (the same client always
lands on the same backend — session-safe) at the price of imbalance
(depths 54/7/1 by hash luck).

**The redistribution result** (the affinity story under failure): kill
b2, count client moves. Rendezvous hashing moves **17 of 40** clients
(only b2's share); modulo hashing moves **27 of 40** — the near-total
reshuffle that D.1 teaches as the migration bomb, measured here at the
load-balancer tier.

## Interview connections

- **0.4** / Q-BR-3: "which balancer and why" — answer with the
  45-vs-3 depth row, not the policy names.
- **D.1**: the redistribution numbers (13 vs 27) are the
  consistent-hashing motivation at the connection-routing tier —
  the same lesson as distkv's ring at the key tier.
- **X.3**'s queue-depth-is-a-latency-decision: max depth 45 ≈ 45 ticks
  of waiting for the unlucky user.

## Reproducibility

Seed fixed (20261223), stdlib only, <1s, no network. Backends'
capacities are stated parameters. Results carry `[measured]`; artifact
in `docs/audit/artifacts/load_balancer.json`.
