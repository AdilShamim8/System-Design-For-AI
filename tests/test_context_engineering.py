"""Tests for labs/code/context_engineering — the budget arithmetic.

Verifies the actual behavior:
  * greedy dominates naive on value (more docs + facts in the same budget)
  * summary packing covers ALL docs at a fraction of the tokens
  * budget never exceeded by any policy
  * the U-shaped attention probe: middle positions weigh least
  * labels separate measured arithmetic from the two assumptions
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from context_engineering.run import (  # noqa: E402
    BUDGET,
    DOCS,
    lost_in_middle_probe,
    pack_greedy,
    pack_naive,
    pack_summary,
    run,
)


def test_greedy_beats_naive_on_facts():
    naive_ids, naive_used = pack_naive(DOCS, BUDGET)
    greedy_ids, greedy_used = pack_greedy(DOCS, BUDGET)
    assert len(greedy_ids) > len(naive_ids), (naive_ids, greedy_ids)
    assert greedy_used <= BUDGET and naive_used <= BUDGET


def test_summary_covers_all_docs_in_fraction():
    sum_ids, sum_used, facts = pack_summary(DOCS, BUDGET)
    assert len(sum_ids) == len(DOCS), "summary packing references every doc"
    assert sum_used < BUDGET * 0.5, "summaries must fit in a fraction of budget"
    assert len(facts) > 0


def test_budget_respected_everywhere():
    for pack in (pack_naive, pack_greedy):
        _ids, used = pack(DOCS, BUDGET)
        assert used <= BUDGET
    _ids, used, _f = pack_summary(DOCS, BUDGET)
    assert used <= BUDGET


def test_greedy_includes_highest_value_docs():
    ids, _ = pack_greedy(DOCS, BUDGET)
    values = {d["id"]: d["value"] for d in DOCS}
    # sla-tiers (value 10) must be in; office-locations (value 2) is
    # the first candidate to be dropped
    assert "sla-tiers" in ids
    if "office-locations" not in ids:
        assert len(ids) < len(DOCS)


def test_u_shape_middle_weighed_least():
    w = lost_in_middle_probe(DOCS)
    assert w[0] == 1.0 and w[-1] == 1.0  # ends strongest
    mid = w[len(w) // 2]
    assert mid == min(w), "the middle position must weigh least"
    assert mid < 0.5


def test_run_labels_measured_vs_assumptions():
    out = run()
    assert "[measured]" in out["note"]
    assert "assumptions" in out["note"] and "illustrative" in out["note"]


def test_cost_per_fact_summary_cheaper():
    out = run()
    assert out["cost_per_fact"]["summary"] < out["cost_per_fact"]["greedy"]


def test_deterministic():
    assert run() == run()
