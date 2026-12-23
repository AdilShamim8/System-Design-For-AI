# delivery_semantics — D.4's guarantees, measured as effects

The log chapter's sharpest distinction — delivery semantics vs *effect*
semantics — stated in prose as "at-least-once plus idempotency is the
exactly-once illusion you built yourself." This module runs the
illusion and counts the effects.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Flaky transport** | duplicates (30% window) and loses (10% window) — never invents | D.4's broker reality |
| **Naive consumer** | processes whatever arrives: duplicates become duplicate effects | — |
| **Idempotent consumer** | dedupe table: at-least-once + dedupe = exactly-once *effect* | D.4's pattern, Q-BR-2 |
| **Transactional consumer** | record + effect in one atomic step: same count, zero-width ambiguity window | D.4's Kafka-transaction paragraph |

## Run

```bash
python -m labs.code.delivery_semantics.run
python -m pytest tests/test_delivery_semantics.py -q
```

## Seeded results (2026-12-23, seed 20261223) — [measured]

100 events through the flaky transport: **117 deliveries, 91 unique**
(26 duplicates, 9 lost).

| Config | Effects | vs intended 100 |
|---|---:|---|
| naive | **117** | +17: duplicates leaked to the outside world |
| idempotent | **91** | exact on delivery: no duplicate effects |
| transactional | **91** | same count; the mechanism difference is the zero-width record↔effect window |

**The reading.** The naive consumer lets 26 duplicate deliveries
become 26 duplicate side effects (117 seen by the world). Idempotency
suppresses every one of them — at-least-once delivery + dedupe table =
exactly-once *effect*, the chapter's own formula, now with counts. What
no consumer config fixes: the **9 losses** — dedupe suppresses
duplicates; it cannot resurrect drops; recovering those is what the
log's replayability is for. The transactional row shows the same
effect count as idempotent — its difference is atomicity (no
crash-window between effect and dedupe-record), which the module
models and reports as `ambiguous_window: 0` rather than pretending to
count crashes.

## Interview connections

- **Q-BR-2** (the queue bank): "at-least-once vs at-most-once vs
  exactly-once" — answer with the 117/91/91 table and the loss row.
- **D.4**'s PERFORM: the dedupe-table pattern is C.2/0.4's
  idempotency-key discipline applied to pipeline stages — and
  `idempotency` (labs/code) is the ledger arithmetic behind this
  module's suppression.
- **lab d2**'s exactly-once discussion: the effects table is its
  companion exhibit.

## Reproducibility

Seed fixed (20261223), stdlib only, <1s, no network. Results carry
`[measured]`; artifact in `docs/audit/artifacts/delivery_semantics.json`.
