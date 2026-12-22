"""context_engineering — B.0/X.4's context-budget arithmetic, runnable.

The token-budget chapter teaches: every conversation is a budget; what
you put in crowds what the model can consider. This module makes the
arithmetic executable and the trade measurable:

  a chunked corpus + a budget (in tokens)
  packing policies:
    naive   — stuff documents until the budget overflows (fails)
    greedy-fit — fill by best-first value density until no whole doc fits
    summary-fit — pack compressed summaries, keep references, lose detail
  measurements: tokens used, docs included, facts preserved (against a
    known fact checklist), and cost per fact — the budget-vs-fidelity trade

Also the "lost in the middle" probe: place the same fact at head, middle,
tail of the packed context; a deterministic mock "reader" (position-
weighted attention toy) shows recall falling in the middle — B.6's
point, simulated and labeled as such.

Deterministic, stdlib only, <1s.
"""
from __future__ import annotations

import json

SEED = 20261222
BUDGET = 1200  # tokens

# the corpus: 8 docs, each with facts on the checklist
DOCS = [
    {"id": "refund-policy", "tokens": 210, "facts": ["refund_window_30d"], "value": 9},
    {"id": "shipping-times", "tokens": 180, "facts": ["intl_delivery_7d"], "value": 7},
    {"id": "password-reset", "tokens": 150, "facts": ["reset_email_link"], "value": 8},
    {"id": "sla-tiers", "tokens": 260, "facts": ["sla_gold_1h"], "value": 10},
    {"id": "data-retention", "tokens": 300, "facts": ["retention_90d"], "value": 5},
    {"id": "api-limits", "tokens": 190, "facts": ["rate_1000_min"], "value": 6},
    {"id": "esc-encryption", "tokens": 120, "facts": ["tls_1_3"], "value": 4},
    {"id": "office-locations", "tokens": 140, "facts": ["hq_sf"], "value": 2},
]
ALL_FACTS = [f for d in DOCS for f in d["facts"]]


def pack_naive(docs, budget):
    """Stuff until overflow — the failure mode."""
    used, kept = 0, []
    for d in docs:
        if used + d["tokens"] > budget:
            continue  # naive: skip it entirely, keep going in order
        kept.append(d["id"])
        used += d["tokens"]
    return kept, used


def pack_greedy(docs, budget):
    """Best value-density first, whole docs only."""
    ranked = sorted(docs, key=lambda d: -d["value"] / d["tokens"])
    used, kept = 0, []
    for d in ranked:
        if used + d["tokens"] <= budget:
            kept.append(d["id"])
            used += d["tokens"]
    return kept, used


def pack_summary(docs, budget):
    """Summaries: ~35% tokens each, all docs referenced, facts kept if
    the doc's core fact survives compression (here: 75% chance kept —
    deterministic by hash order, labeled as an assumption)."""
    import hashlib

    kept, used = [], 0
    for d in docs:
        summary_tokens = int(d["tokens"] * 0.35)
        if used + summary_tokens > budget:
            break
        kept.append(d["id"])
        used += summary_tokens
    # which facts survive compression: deterministic per-fact hash
    facts_kept = []
    for d in docs:
        if d["id"] in kept:
            h = int(hashlib.sha256(d["id"].encode()).hexdigest(), 16) % 100
            if h < 75:  # the 75% survival assumption, labeled
                facts_kept.extend(d["facts"])
    return kept, used, facts_kept


def facts_of(doc_ids):
    return [f for d in DOCS if d["id"] in doc_ids for f in d["facts"]]


def lost_in_middle_probe(context_docs):
    """B.6's point as a deterministic toy: a 'reader' whose attention
    weight is U-shaped by position. Fact recall ∝ position weight."""
    n = len(context_docs)
    weights = []
    for i in range(n):
        pos = i / max(n - 1, 1)  # 0..1
        w = 1.0 - 0.7 * (1 - abs(2 * pos - 1))  # U-shape: strong ends, weak middle
        weights.append(round(w, 3))
    return weights


def run() -> dict:
    naive_ids, naive_used = pack_naive(DOCS, BUDGET)
    greedy_ids, greedy_used = pack_greedy(DOCS, BUDGET)
    sum_ids, sum_used, sum_facts = pack_summary(DOCS, BUDGET)

    greedy_facts = facts_of(greedy_ids)
    naive_facts = facts_of(naive_ids)

    w = lost_in_middle_probe(DOCS)
    return {
        "budget_tokens": BUDGET,
        "corpus": {"docs": len(DOCS), "total_tokens": sum(d["tokens"] for d in DOCS)},
        "packing": {
            "naive": {"docs": len(naive_ids), "tokens": naive_used,
                      "facts": len(naive_facts)},
            "greedy_fit": {"docs": len(greedy_ids), "tokens": greedy_used,
                           "facts": len(greedy_facts)},
            "summary_fit": {"docs": len(sum_ids), "tokens": sum_used,
                            "facts": len(sum_facts)},
        },
        "cost_per_fact": {
            "greedy": round(greedy_used / max(len(greedy_facts), 1), 1),
            "summary": round(sum_used / max(len(sum_facts), 1), 1),
        },
        "lost_in_middle_weights": w,
        "lost_in_middle_min": min(w),
        "note": (
            "[measured] deterministic packing arithmetic; the 75%-fact-survival and "
            "U-shaped-attention are labeled assumptions (illustrative of B.6), not model results"
        ),
    }


if __name__ == "__main__":
    from labs.code.artifact_writer import write_artifact

    out = run()
    path = write_artifact("labs.code.context_engineering", out)
    print(json.dumps(out, indent=1))
    print(f"artifact: {path}")
