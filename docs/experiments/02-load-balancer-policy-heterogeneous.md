# Experiment 02 — Load-balancer policy on a heterogeneous cluster

**Format:** research question · hypothesis · environment · configuration ·
baseline · metrics · sample size · results · limitations · reproduction.

## Research question

On a cluster with unequal backend capacities, how much does the
balancing *policy* (blind count-rotation vs work-aware) change
worst-case queue depth — the number that becomes a user's wait?

## Hypothesis

Round-robin's equal-count split overloads the weak backends (their
queue grows at arrival-minus-drain rate) while the strong backend
idles; least-connections should route roughly in proportion to
capacity and hold depth near zero.

## Environment

- `labs/code/load_balancer` (seed 20261223), discrete-event simulation.
- Backends: b1, b2 at drain capacity 1.0/tick; b3 at 3.0/tick
  (STATED parameters — a two-generation-old cluster shape).
- **Simulation**, not a load test against real servers.

## Configuration

300 requests arriving 2 per tick; work mix 55% short (1.0) / 45% long
(4.0) — mean arrival work 2.9/tick vs total drain 5.0/tick
(near-saturation for the weak backends under count-splitting).

## Baseline

Round-robin (the default policy everywhere defaults start).

## Metrics

Routing counts per backend; final queue depth per backend; max queue
depth (worst-case wait, in ticks); client-moves-on-failure (for the
hash policy's redistribution side-question).

## Sample size

300 requests per policy, one deterministic seeded run.

## Results — [measured]

| Policy | Routed b1/b2/b3 | Final depths | Max depth |
|---|---|---|---:|
| round_robin | 100/100/100 | 45/30/0 | **45** |
| least_conn | 72/64/164 | 3/3/2 | **3** |
| hash (rendezvous) | 86/110/104 | 26/53/0 | 53 |

Max queue depth falls **15×** (45 → 3) from the policy choice alone.
The redistribution side-result: killing b2 moves 17 of 40 clients under
rendezvous hashing vs 27 of 40 under modulo — the consistent-hashing
lesson (D.1) measured at the connection tier.

Hypothesis supported and exceeded: least-connections' routing
(164/300 ≈ 55% to the 3× backend) is *better* than strict capacity
proportion (3/5 = 60%) would predict — it also reacts to the long-job
mix, which proportional split would miss.

## Limitations

- Capacities and work mix are stated parameters, chosen to make the
  regimes visible at 300 samples.
- Depth-at-end is one slice; a depth *timeseries* would show whether
  45 is a steady state or a transient — the single number should not
  be read as "always 45".
- One arrival pattern; adversarial patterns (all-long bursts aimed at
  one hash bucket) are unexplored.

## Reproduction

```bash
python -m labs.code.load_balancer.run
python -m pytest tests/test_load_balancer.py -q
```

Artifact: `docs/audit/artifacts/load_balancer.json` (git-SHA-tagged).
