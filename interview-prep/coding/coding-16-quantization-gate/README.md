# Coding 16 — The Quantization Gate

**Time budget: 45 min.** Open book (docs, not solutions). Narrate your
tradeoffs.

## The scenario

Infra screen: "We want to halve serving cost by moving a layer to int8.
The eval owner says outputs look nearly identical. Leadership asks
whether it's safe to ship. Build the evidence, including the one
measurement the eval owner didn't run." 45 minutes. Stdlib only — the
quantization math is the screen, not a library.

## Your task

1. Implement symmetric per-tensor int8: `scale = max|w|/127`, round,
   dequant at use. Assert the rounding error bound (`err <= scale/2`).
2. Generate a mock linear layer with 2% heavy-tailed outliers (the
   `labs/code/quantization` setup) and measure mean cosine similarity
   vs fp16. [Expected: ~0.9987 — the eval owner's number.]
3. Measure what they didn't: **ranking agreement** (Kendall tau over
   probe orderings). [Expected: ~0.66 — outputs similar, ordering
   fragile.]
4. The int4 row: same measurement. [Expected: cos ~0.85, tau ~0.03 —
   the cliff.]
5. The outlier-clip variant (clip to p99, then quantize): report BOTH
   directions honestly. [Expected: scale shrinks ~5.6× but magnitude
   error on the clipped weights explodes ~200× — the mitigation trade.]
6. The ship decision in ≤4 sentences: what gates the rollout (an
   eval suite, not a cosine), and what the tau row says about where
   int8 is unsafe in a RAG stack (the reranker).

## Rules of engagement

- Deterministic seed; the mock layer is STATED, never a production
  claim.
- Run it: `python -m labs.code.quantization.run` is the REPRO.

## After your attempt

Open [SOLUTION.md](./SOLUTION.md). Grade yourself against the rubric.
