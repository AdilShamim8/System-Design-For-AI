# event_ordering — causality, version clocks, and the theorem measured

D.4 orders events by *the log* (the imposed total order). The other
ordering story — causality across machines without a global clock, and
the two clocks that chase it — is classic distributed-systems content
this repo teaches nowhere as runnable. This module runs both clocks
against a generated causal graph and measures the theorem.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Generated causal graph** | 30 events over 3 nodes; 60% carry a happens-before edge ("acted on a seen event"); ground truth = transitive closure over message edges *and* node-local sequence edges | the causal-gap D.4 leaves open |
| **Lamport clock** | scalar `max(local, received)+1` — a total order respecting causality | the classic (D.4's terms) |
| **Vector clock** | per-node components, componentwise-max merge on receipt | delivery_semantics' sibling |

## Run

```bash
python -m labs.code.event_ordering.run
python -m pytest tests/test_event_ordering.py -q
```

## Seeded results (2026-12-24, seed 20261224) — [measured]

30 events, 435 pairs: **285 causal, 150 concurrent** (ground truth =
transitive closure of both edge kinds).

| Clock | Bytes/event | False-causal | Missed-causal |
|---|---:|---:|---:|
| lamport (scalar) | 4 | **150** (= every concurrent pair) | 0 |
| vector (per-node) | 12 | **0** | **0** |

**The reading — the theorem, measured.** Lamport's scalar clock never
*misses* a causal edge (0 missed) but its total order **invents**
comparisons: all 150 concurrent pairs get a false ordering — exactly
the concurrency count, which is the theorem. Vector clocks are exact
both ways (0/0): they distinguish causal from concurrent at the price
of 3× bytes per event and O(n) comparison. That trade is why real
systems ship vectors in message payloads, why Dynamo-style stores
detect write conflicts with them, and why D.4's log exists at all: the
log *imposes* the total order Lamport only pretends to have — the
sequencer that makes concurrent events stop mattering.

**Engineering honesty:** the first pass had my vector clock wrong (155
"false-causal" — impossible for a correct clock) and the ground truth
wrong (it ignored node-local sequence edges through which information
flows); both fixed and the commit says so.

## Interview connections

- **Q-BR-2** (the queue bank): "how do you detect concurrent writes?"
  — vector clock's 0/0 row.
- **D.4**: the log = imposed total order; this module = the world
  *before* imposing it, which is why the log wins operationally.
- **D.1's** hot-partition skew: causality is why chat traffic is
  skew-sensitive — vector size grows with participant count.

## Reproducibility

Seed fixed (20261224), stdlib only, <1s, no network. Ground truth
labeled (transitive closure of generated edges); results carry
`[measured]`. Artifact in `docs/audit/artifacts/event_ordering.json`.
