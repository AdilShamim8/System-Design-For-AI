"""Tests for labs/code/model_routing — the cost/quality trade.

Verifies the actual behavior:
  * difficulty gating cuts cost dramatically vs all-large
  * quality cost of gating is bounded (the trade, quantified)
  * quality-per-dollar improves several-fold under routing
  * the cascade (deterministic check) matches gating here — and the
    module SAYS the interesting difference is under unknown difficulty
  * escalation counts are populated (cascade does escalate)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

import random

from model_routing.run import (  # noqa: E402
    AVG_TOKENS,
    SEED,
    TIERS,
    gen_workload,
    quality_on,
    route_cascade,
    route_difficulty,
    run,
    simulate,
)


def _workload():
    return gen_workload(random.Random(SEED), 100)


def test_gating_cuts_cost_dramatically():
    wl = _workload()
    rng = random.Random(SEED)
    big = simulate(lambda q: "large", wl, rng)
    gated = simulate(route_difficulty, wl, rng)
    assert gated["cost_usd"] < big["cost_usd"] / 4, (big, gated)


def test_quality_cost_of_gating_is_bounded():
    wl = _workload()
    rng = random.Random(SEED)
    big = simulate(lambda q: "large", wl, rng)
    gated = simulate(route_difficulty, wl, rng)
    drop = big["mean_quality"] - gated["mean_quality"]
    assert 0 < drop < 0.10, drop  # real but bounded: the trade


def test_quality_per_dollar_improves():
    wl = _workload()
    rng = random.Random(SEED)
    big = simulate(lambda q: "large", wl, rng)
    gated = simulate(route_difficulty, wl, rng)
    assert gated["quality_per_dollar"] > 3 * big["quality_per_dollar"]


def test_cascade_escalates():
    wl = _workload()
    rng = random.Random(SEED)
    cas = simulate("cascade", wl, rng)
    assert cas["escalations"] > 0
    assert cas["tier_mix"]["small"] + cas["tier_mix"]["medium"] > 0


def test_cascade_matches_gating_on_known_difficulty():
    """With difficulty visible in the query, the deterministic check
    reproduces difficulty gating exactly — the honest finding the
    README reports; the cascade's real value is unknown difficulty."""
    wl = _workload()
    rng = random.Random(SEED)
    gated = simulate(route_difficulty, wl, rng)
    cas = simulate("cascade", wl, rng)
    assert cas["cost_usd"] == gated["cost_usd"]
    assert cas["mean_quality"] == gated["mean_quality"]


def test_quality_model_direction():
    for diff in ("easy", "medium", "hard"):
        assert quality_on("large", diff) >= quality_on("medium", diff) >= quality_on("small", diff) - 0.05


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "STATED parameters" in out["note"]
    assert [r["policy"] for r in out["table"]] == [
        "route_all_large", "route_difficulty", "cascade",
    ]


def test_deterministic():
    assert run() == run()
