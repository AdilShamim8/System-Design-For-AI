# message_queue — the queue's failure path: poison, retries, DLQ

D.4 teaches the log; x3 teaches backpressure; the queue's own failure
path — poison messages, redelivery policy, dead-letter routing — is the
production gap this module runs and measures.

## What it implements

| Piece | What it answers | Where taught |
|---|---|---|
| **Bounded queue + poison set** | 5% of messages fail deterministically — the poison class every real pipeline eventually meets | lab b7/b8's retry walls |
| **Infinite retry** | no DLQ: failures requeue forever | the naive default |
| **DLQ at 3 deliveries** | dead-letter after the standard retry budget | the production default |
| **DLQ at 1** | dead-letter on first failure — the aggressive config | the trade variant |

## Run

```bash
python -m labs.code.message_queue.run
python -m pytest tests/test_message_queue.py -q
```

## Seeded results (2026-12-24, seed 20261224) — [measured]

300 messages (287 good / 13 poison, FIFO requeue):

| Config | Good completed | Redeliveries | DLQ (poison/total) | Ticks to drain |
|---|---:|---:|---|---:|
| no_dlx | 287/287 | **213** | — (0) | **never** (loop guard @500) |
| dlq_at_3 | 287/287 | 26 | **13/13** | 326 |
| dlq_at_1 | 287/287 | 0 | **13/13** | **300** |

**The reading.** Without a DLQ, poison never resolves: 13 messages in
permanent orbit, 213 redeliveries, and the queue *never drains* (the
loop guard stops the simulation — the honest way to show an infinite
process). FIFO requeue means good traffic still flows (287/287 — no
starvation in this configuration; the *retry load* is the cost: 8× the
DLQ configs' redelivery volume, the amplification `timeout_retry`
measures in the HTTP world). DLQ-at-3 drains in 326 ticks with **full
poison recall and zero false positives** (13/13 poison, nothing else).
DLQ-at-1 drains fastest — and the table honestly shows *why it looks
free here*: this workload has zero transient failures, so nothing
non-poison ever fails; with transient failures present, at-1 would
dead-letter recoverable messages — the config trade the reading names.

## Interview connections

- **Q-BR-2** (the queue bank): "what happens when a message keeps
  failing?" — the no-DLQ row *is* the answer.
- **b7/b8**'s retry walls: this is the queue-side sibling of the
  HTTP-side `timeout_retry` module — same amplification lesson,
  different transport.
- **D.4**'s replayability: the DLQ is the manual-replay surface —
  triage, fix, replay — the log discipline applied to failures.

## Reproducibility

Seed fixed (20261224), stdlib only, <1s, no network. Results carry
`[measured]`; artifact in `docs/audit/artifacts/message_queue.json`.
