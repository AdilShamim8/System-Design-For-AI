"""kv_cache — B.0's prefill/decode asymmetry, measured.

B.0 teaches that generation is a two-phase process and B.2/07-diagram
reference KV caching as the mechanism; the cost model — WHY a cached
prefix makes the second turn cheap — is the LLM-serving table this
module runs:

  a mock transformer forward: per-token cost = (context processed)
    x (attention cost quadratic in the KEPT context) — the stated model
  two phases made explicit:
    prefill: process the prompt ONCE (no cache: every token pays full
      attention over everything before it)
    decode:  each new token attends over the kept context (the KV
      cache) and costs O(kept) — plus O(1) per new token's own work
  conversations: a 3-turn chat under two configurations:
    no cache — every turn reprocesses the full history (the prompt
      grows; prefill cost grows with it)
    cached    — prefix hit: the prior turns' KV is reused; the new
      turn pays only (new tokens) attention over the kept context

Measurements per turn and total: tokens processed for prefill, tokens
of attention work (the compute story), the cache hit prefix length,
and the cumulative compute ratio.

Deterministic (seeded where needed), stdlib only, <1s. The cost model
is STATED (attention over kept context, linear per token) — not a
claim about any specific transformer.
"""
from __future__ import annotations

import json

TURNS = [
    {"role": "user", "tokens": 40},
    {"role": "assistant", "tokens": 120},
    {"role": "user", "tokens": 60},
    {"role": "assistant", "tokens": 200},
    {"role": "user", "tokens": 30},
    {"role": "assistant", "tokens": 150},
]


def attention_work(processed: int, kept: int, new: int) -> int:
    """STATED cost model: processing `new` tokens with `processed` context
    already handled costs new x (kept + new) attention pairs (each new
    token attends over the kept context plus the newer ones)."""
    return new * (kept + new)


def simulate(use_cache: bool) -> dict:
    history: list[dict] = []
    rows = []
    total_work = 0
    total_prefill_tokens = 0
    for i, turn in enumerate(TURNS):
        new = turn["tokens"]
        if use_cache:
            kept = sum(t["tokens"] for t in history)  # prefix in cache
            prefill_new = new  # only the new turn's tokens
        else:
            kept = sum(t["tokens"] for t in history)
            prefill_new = kept + new  # reprocess EVERYTHING
        # prefill phase: process this turn's tokens attending over kept
        work = attention_work(0, kept, prefill_new if turn["role"] == "user" else new)
        if turn["role"] == "assistant":
            # decode phase: each assistant token attends over context-so-far
            # (kept + own prompt) — in BOTH configs the KV of earlier turns
            # exists by now (recomputed or cached), so decode cost is equal;
            # the CONFIG difference is prefill, which is the module's point
            work += attention_work(0, kept + new, new) - new * new
        total_prefill_tokens += prefill_new if turn["role"] == "user" else 0
        total_work += work
        rows.append({"turn": i + 1, "role": turn["role"],
                     "new_tokens": new, "prefill_tokens_processed": prefill_new if turn["role"] == "user" else 0,
                     "kept_context": kept,
                     "attention_pairs": work})
        history.append(turn)
    return {
        "config": "cached" if use_cache else "no_cache",
        "turns": len(TURNS),
        "total_prefill_tokens": total_prefill_tokens,
        "total_attention_pairs": total_work,
        "table": rows,
    }


def run() -> dict:
    nc = simulate(False)
    c = simulate(True)
    ratio = round(nc["total_attention_pairs"] / c["total_attention_pairs"], 1)
    return {
        "conversation": "3 user turns (40/60/30) + 3 assistant turns (120/200/150)",
        "table": [nc, c],
        "compute_ratio_no_cache_over_cache": ratio,
        "reading": (
            f"without the KV cache the conversation reprocesses its whole "
            f"history every turn ({nc['total_prefill_tokens']} prefill "
            f"tokens vs {c['total_prefill_tokens']}); the attention-work "
            f"gap is {ratio}x — the cache turns O(history^2) growth into "
            f"O(new x kept) per turn, which is why multi-turn chat is "
            f"affordable at all and why prefix caching is a billing line "
            f"item on real providers"
        ),
        "note": "[measured] seeded simulation; attention cost model is STATED (per-token linear over kept context), not a claim about any transformer",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.kv_cache", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
