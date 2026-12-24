# Coding 18 — The Second-Turn Arithmetic

**Time budget: 35 min.** Open book (docs, not solutions). Narrate your
tradeoffs.

## The scenario

Model-serving screen: "Our chat product's per-turn serving cost grows
superlinearly with conversation length. The infra team says 'cache
the KV' and the finance team asks exactly what that saves. Build the
arithmetic that answers finance." 35 minutes. Stdlib only.

## Your task

1. Model the two phases explicitly: prefill (process the prompt;
   per-token cost linear in kept context) and decode (each new token
   attends over kept context). State the model as a model.
2. Run the 3-turn conversation (40/60/30 user tokens, 120/200/150
   assistant) with NO cache: total prefill tokens. [Expected: 710
   — every turn reprocesses full history.]
3. Same conversation with cached prefixes. [Expected: 130 prefill
   tokens — only new content.]
4. The total-work ratio and its growth story. [Expected: 2.1× total
   attention work in 3 turns; state why it GROWS with conversation
   length — quadratic recompute vs linear.]
5. The billing line in ≤4 sentences: why providers price cached-prefix
   tokens below fresh ones, and why the same arithmetic is the
   prompt-caching line item in X.4's bill.

## Rules of engagement

- Deterministic; the cost model is STATED (linear per token), never
  a transformer claim.
- Decode cost must be EQUAL in both configs in your accounting —
  the config difference is prefill (the first pass's muddle is the
  classic mistake: state it).
- Run it: `python -m labs.code.kv_cache.run` is the REPRO.

## After your attempt

Open [SOLUTION.md](./SOLUTION.md). Grade yourself against the rubric.
