# Coding 14 — The Lock That Lied

**Time budget: 45 min.** Open book (docs, not solutions). Narrate your
tradeoffs.

## The scenario

Platform screen: "Our checkout service takes a distributed lock
(Redis, TTL 10 seconds) around the payment-write step. We still got a
double-charge incident last week: two pods wrote the same payment.
The lock logs show both pods HELD the lock — the second acquisition
happened 10.2 seconds after the first. Diagnose it, fix it, and tell
us how you'd *test* the fix." 45 minutes. Stdlib only.

## Your task

1. Diagnose the incident: name the exact mechanism (what the TTL
   expiry means when the holder is still mid-work), and why the lock
   service *cannot* prevent it.
2. Implement the **TTL lease lock** with fencing tokens (monotonic
   grant counter) — `acquire(node, now) -> token | None`.
3. Implement the **fenced store**: writes carry tokens; a token lower
   than the store's last-seen is rejected.
4. Drive the scenario: holder A stalls past TTL; B acquires at TTL;
   both write — B first (prompt), A late (stalled). Measure: double
   writes committed unfenced vs blocked fenced. [Reference numbers in
   `labs/code/distributed_lock`: 4 committed unfenced vs 2 blocked
   fenced, 2 split-brain windows.]
5. Answer the test question: how would you prove the fix works — what
   do you assert, and what can't you assert (the split-brain window
   still exists; only its damage is gone)?

## Rules of engagement

- Deterministic clock (integer ticks); no sleeps, no threads.
- The store's rejection is *downstream*: the lock service itself must
  not gain any new power.
- Your measured table is the deliverable; "it works" is not.

## After your attempt

Open [SOLUTION.md](./SOLUTION.md). Grade yourself against the rubric.
