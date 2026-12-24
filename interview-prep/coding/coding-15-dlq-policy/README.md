# Coding 15 — Ship the DLQ Policy

**Time budget: 40 min.** Open book (docs, not solutions). Narrate your
tradeoffs.

## The scenario

Platform screen: "Our order pipeline consumes from a queue and 5% of
messages fail permanently — malformed payloads from one badly
versioned producer. The current consumer retries forever, so the queue
never drains and the retry volume is eating our throughput. Design the
failure path: retry budget, dead-letter routing, and the triage
surface. Show me the numbers." 40 minutes. Stdlib only.

## Your task

1. Simulate 300 messages, 5% poison, FIFO requeue (the
   `labs/code/message_queue` setup — run it for the reference
   numbers: 213 redeliveries, queue never drains).
2. Implement DLQ-at-3: full poison recall, bounded retries. [Expected:
   13/13 captured, zero false positives, drains in ~326 ticks.]
3. Implement DLQ-at-1 and state when it is wrong (the transient
   failure it would dead-letter).
4. The operator question in ≤4 sentences: what does the DLQ's
   retention have to do with replayability, and who reads it
   (the manual triage surface — name the runbook line items).
5. One sentence: why this queue-side policy is the same lesson as
   `timeout_retry`'s call-side budget, and how `retry_amplification`'s
   measured table completes it.

## Rules of engagement

- Deterministic tick loop; messages are (id, poison) with a seeded
  generator.
- Every policy decision must be a pure function of
  (deliveries_so_far, max_deliveries) — no magic.
- Run it: `python -m labs.code.message_queue.run` is the REPRO.

## After your attempt

Open [SOLUTION.md](./SOLUTION.md). Grade yourself against the rubric.
