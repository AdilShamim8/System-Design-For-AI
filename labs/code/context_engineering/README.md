# context_engineering — the context-budget arithmetic, runnable

B.0/X.4 teach that every conversation is a budget; this module makes the
budget arithmetic executable and the fidelity trade measurable. It also
carries a deterministic toy of B.6's lost-in-the-middle effect, honestly
labeled as an assumption-shaped probe rather than a model measurement.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Three packing policies** | naive (stuff in order), greedy-fit (value-density first, whole docs), summary-fit (~35% tokens per doc, references kept) | B.0, X.4 |
| **Cost-per-fact** | tokens spent per checklist fact preserved — the budget-vs-fidelity exchange rate | X.4 |
| **U-shaped probe** | position-weighted "attention" toy: ends strong, middle weak | B.6 |

## Run

```bash
python -m labs.code.context_engineering.run
python -m pytest tests/test_context_engineering.py -q
```

## Seeded results (2026-12-22) — [measured]

Corpus: 8 docs, 1,550 tokens total; budget 1,200.

| Policy | Docs included | Tokens used | Facts kept | Cost/fact |
|---|---:|---:|---:|---:|
| naive | 5 | 1,100 | 5 | — |
| greedy-fit | 6 | 1,110 | 6 | 185.0 |
| summary-fit | **8** | **540** | 6 | **90.0** |

**The reading.** Naive in-order packing strands 3 docs worth of budget
(skip-and-continue leaves holes). Greedy value-density fitting includes
6 docs including the highest-value one (sla-tiers), within the same
budget. Summary fitting covers **every** doc at 44% of the budget — but
facts survive compression only probabilistically (6 of 8 kept under the
module's stated 75%-survival assumption). Cost-per-fact halves
(185→90): compression is *cheap breadth*; full text is *expensive
depth*. Which one a product needs is the context-engineering call B.0
trains — and the numbers above are the exhibit.

The lost-in-middle probe: position weights run 1.0 → 0.3 → 1.0 across
the packed context (U-shape; middle minimum 0.3). **This is an
assumption-shaped toy** — the module's note and tests say so — used to
*illustrate* why B.6 recommends head/tail placement of critical facts;
it is not a claim about any real model's attention.

## Interview connections

- **B.0/X.4**: "how do you decide what goes in the context?" — answer
  with the cost-per-fact exchange rate, not vibes.
- **B.6** (lost in the middle): run the probe, then place the fact at
  the ends as the chapter recommends.
- **Q-GEN-2** (the context bank question): the 540-token full-coverage
  row is the "why summaries" answer.

## Reproducibility

Deterministic, stdlib only, <1s, no network. The two assumptions (75%
fact-survival under compression; U-shaped attention) are named in the
output `note` and README; everything else is arithmetic. Artifact in
`docs/audit/artifacts/context_engineering.json`.
