# model_routing — the cost/quality routing decision, measured

X.4's cost chapter (the bill nobody warned you about) and the coding-12
cost optimizer teach "route to the cheapest model that passes your
quality bar" as reasoning. This module runs the routing tier and puts
the trade on one table.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Three-tier family** | small / medium / large with stated price-per-1k and quality — parameters of the simulation, not claims about real models | X.4, one-pager 03 |
| **all-large** | the expensive default: max quality, max bill | — |
| **difficulty gating** | easy→small, medium→medium, hard→large | coding-12 |
| **cascade** | try small, verify, escalate on check-failure (the self-verification pattern) | B.8's eval-gated escalation |

## Run

```bash
python -m labs.code.model_routing.run
python -m pytest tests/test_model_routing.py -q
```

## Seeded results (2026-12-23, seed 20261223) — [measured]

100 queries (50% easy / 30% medium / 20% hard), 800 tokens each; tiers
stated at $0.10 / $0.80 / $6.00 per 1k with quality 0.70/0.85/0.95:

| Policy | Cost | Mean quality | Quality/$ (×1000) | Tier mix (s/m/l) |
|---|---:|---:|---:|---|
| all-large | **$480.00** | 0.948 | 1.98 | 0/0/100 |
| difficulty-gated | $105.92 | 0.886 | 8.36 | 44/40/16 |
| cascade | $105.92 | 0.886 | 8.36 | 44/40/16 |

**The reading.** Routing cuts the bill **4.5×** ($480 → $105.92) for a
quality cost of **6.2 points** (0.948 → 0.886) — quality-per-dollar
improves 4.2×. That is the whole trade in one row: the flagship tier is
a quality insurance policy whose premium is 4.5× the bill, and whether
it's worth it depends on which queries *need* it (here: only the 16
hard ones).

**The honest cascade finding.** The cascade row is *identical* to
gating — and the module says so rather than engineering a difference:
with query difficulty *visible*, the deterministic quality-check
reproduces perfect difficulty knowledge, so both routes pick the same
tiers. The cascade's real value appears when difficulty is **unknown** —
it buys difficulty-blind routing at the price of escalate-and-retry
costs — which this simulation cannot show without fabricating a check
that errs, so it's stated as the design difference, not a measured row.
(72 escalation-steps are counted and reported: 40 medium-route and 16
large-route queries each passed through failed small/medium checks
first, per the quality model's stated gaps.)

## Interview connections

- **X.4** / Q-CC-9 (the cost bank): answer "when do you route" with
  the 4.5×/−6.2% row, not "use a small model."
- **coding-12** (cost optimizer): this module is its runnable sibling.
- **B.8**'s eval-gated escalation: the cascade IS that pattern at the
  model tier.

## Reproducibility

Seed fixed (20261223), stdlib only, <1s, no network. Results carry
`[measured]` for the simulation; tier prices/qualities are labeled
STATED parameters — never presented as facts about real models.
Artifact in `docs/audit/artifacts/model_routing.json`.
