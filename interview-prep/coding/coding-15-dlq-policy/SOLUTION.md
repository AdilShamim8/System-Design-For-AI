# Coding 15 — Solution & Rubric

## The reference implementation

`labs/code/message_queue/run.py` (run it; the artifact carries the
numbers). Policy = pure function of deliveries: `dead_letter if
deliveries >= max_deliveries`.

## The numbers (seeded, 2026-12-24)

| Config | Redeliveries | DLQ | Drains |
|---|---:|---|---|
| no_dlx | 213 | — | never (loop guard) |
| dlq_at_3 | 26 | 13/13 poison | 326 ticks |
| dlq_at_1 | 0 | 13/13 poison | 300 ticks |

## Rubric

| Signal | Looks like | Pts |
|---|---|---:|
| Dead-letters at threshold, not before | `deliveries >= max` not `>` | 10 |
| Full recall, zero false positives | asserts both from the run | 10 |
| The no-DLQ row is measured, not asserted | redeliveries + never-drains shown | 10 |
| DLQ-at-1's failure mode named | dead-letters transient failures | 10 |
| Retention ↔ replayability connected | DLQ is the log discipline applied to failures (D.4) | 10 |
| Same-lesson connection | queue-side budget = call-side `timeout_retry`; `retry_amplification` completes it with the fleet view | 10 |

**60/60**: the policy is 10 lines; the screen is whether you know the
queue NEVER draining is a measured fact and the DLQ is the replay
surface, not just an error dumpster.
