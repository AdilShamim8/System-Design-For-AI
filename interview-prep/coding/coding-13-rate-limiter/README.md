# Coding 13 — Ship the Right Rate Limiter

**Time budget: 45 min.** Open book (docs, not solutions). Narrate your
tradeoffs.

## The scenario

Platform screen: "Our search API is getting hammered. The on-call added
a fixed-window limiter — 5 requests/second per API key — and two things
happened: a big customer complained that legitimate traffic at the top
of each second still gets 429s, and during a retry storm our own
backoff-without-jitter clients synchronized and took the service down
anyway. Fix the limiter and tell us why the storm still hurt." 45
minutes. Stdlib only — this screen is about the *algorithm choice*, not
a dependency.

## Your task

1. Implement **fixed-window** limiting (5/s). Feed it a client that
   sends 10 requests at t=0.95 (straddling the second boundary) and
   measure what gets admitted. [The boundary artifact you should find:
   ~2× the configured rate at the edge.]
2. Implement **token bucket** (rate 5/s, capacity 5). Same client:
   measure edge admissions. [The controlled-burst behavior: exactly
   capacity at the edge, refill after.]
3. Implement **sliding-window approximation** (two-window weighted
   count). Same client: measure edge admissions vs the exact sliding
   log's answer.
4. The storm question: explain in ≤4 sentences why backoff *without
   jitter* still synchronized the herd, and what the recovery-slot load
   looks like with full jitter (you may reference
   `labs/code/timeout_retry`'s measured table).
5. Name which limiter ships for the API and which for the internal
   retry path, with one sentence of justification each.

## Rules of engagement

- Deterministic clocks (no `time.sleep`); the interview values a
  discrete-event loop over wall-clock timing.
- Every algorithm must expose `allow(t: float) -> bool`.
- Record edge admissions in [0.95, 1.05] — the artifact your measurement
  hunts.
- Run it: your own harness or `python -m labs.code.rate_limiter.run`
  for the reference behaviors (that module is the REPRO for the
  expected numbers).

## After your attempt

Open [SOLUTION.md](./SOLUTION.md). Grade yourself against the rubric.
