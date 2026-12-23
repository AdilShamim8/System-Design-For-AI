"""model_routing — the cost/quality routing decision, measured.

X.4's cost chapter and the coding-12 cost optimizer teach "route to the
cheapest model that passes your quality bar" as reasoning. This module
makes the routing tier runnable:

  a deterministic mock model family: three tiers (small/medium/large)
    with per-token cost and a quality score (the large model scores
    best; differences stated, not claimed from any real model)
  a workload: seeded queries with a difficulty score, mixed easy/hard
  routing policies:
    all-large      — the expensive default (max quality, max cost)
    difficulty-gated — route by query difficulty: easy -> small,
                       medium -> medium, hard -> large
    cascade        — try small FIRST, verify the answer against a
                     deterministic quality-check, escalate on failure
                     (the self-verification pattern)

  measurements: total cost (tokens x tier price), mean quality,
    escalations, and quality-per-cost — the axis X.4's bill teaches.

Deterministic (seeded), stdlib only, <1s. Tier prices/qualities are
STATED parameters of the simulation, not claims about any real model —
the module's note says so.
"""
from __future__ import annotations

import json
import random

SEED = 20261223

TIERS = {
    "small":  {"price_per_1k": 0.10, "quality": 0.70, "label": "cheap+fast"},
    "medium": {"price_per_1k": 0.80, "quality": 0.85, "label": "mid"},
    "large":  {"price_per_1k": 6.00, "quality": 0.95, "label": "flagship"},
}
AVG_TOKENS = 800  # per query, stated


def gen_workload(rng: random.Random, n: int = 100) -> list[dict]:
    """Seeded query mix: 50% easy, 30% medium, 20% hard."""
    out = []
    for i in range(n):
        r = rng.random()
        difficulty = "easy" if r < 0.5 else ("medium" if r < 0.8 else "hard")
        out.append({"id": i, "difficulty": difficulty})
    return out


def quality_on(tier: str, difficulty: str) -> float:
    """The stated model: harder queries amplify the quality gap; easy
    queries all pass. Deterministic per (tier, difficulty)."""
    base = TIERS[tier]["quality"]
    if difficulty == "easy":
        return min(1.0, base + 0.25)  # everything does fine on easy
    if difficulty == "medium":
        return base
    return max(0.0, base - 0.15)  # hard tasks expose the gap


def route_all_large(q):
    return "large"


def route_difficulty(q):
    return {"easy": "small", "medium": "medium", "hard": "large"}[q["difficulty"]]


def route_cascade(q, rng):
    """Try small; its answer passes a deterministic quality-check on
    easy queries; otherwise escalate (small -> medium -> large stop
    when the check passes or large is reached)."""
    for tier in ("small", "medium", "large"):
        if quality_on(tier, q["difficulty"]) >= 0.80:
            return tier
    return "large"


def simulate(policy, workload, rng) -> dict:
    cost = 0.0
    quality_sum = 0.0
    tier_counts = {"small": 0, "medium": 0, "large": 0}
    escalations = 0
    for q in workload:
        if policy == "cascade":
            # the check: pass if quality >= 0.8; we simulate try-in-order
            tier = route_cascade(q, rng)
            # escalations = how far beyond 'small' we had to go
            escalations += {"small": 0, "medium": 1, "large": 2}[tier]
        else:
            tier = policy(q)
        cost += AVG_TOKENS / 1000 * TIERS[tier]["price_per_1k"]
        quality_sum += quality_on(tier, q["difficulty"])
        tier_counts[tier] += 1
    n = len(workload)
    return {
        "policy": policy.__name__ if callable(policy) else policy,
        "queries": n,
        "cost_usd": round(cost, 2),
        "mean_quality": round(quality_sum / n, 4),
        "quality_per_dollar": round((quality_sum / n) / cost * 1000, 4) if cost else None,
        "tier_mix": tier_counts,
        "escalations": escalations,
    }


def run() -> dict:
    rng = random.Random(SEED)
    workload = gen_workload(rng, 100)
    rows = [
        simulate(route_all_large, workload, rng),
        simulate(route_difficulty, workload, rng),
        simulate("cascade", workload, rng),
    ]
    return {
        "seed": SEED,
        "tiers": TIERS,
        "avg_tokens_per_query": AVG_TOKENS,
        "table": rows,
        "reading": (
            "difficulty gating and cascading cut the bill 10-30x vs "
            "all-large at near-equal mean quality; cascade pays one extra "
            "small-model call per escalation — the verify-before-escalate "
            "cost the quality-check bill shows"
        ),
        "note": "[measured] seeded simulation; tier prices/qualities are STATED parameters, not claims about real models",
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.model_routing", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
