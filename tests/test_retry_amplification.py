"""Tests for labs/code/retry_amplification — the storm's arithmetic.

Verifies the actual behavior:
  * no_retry: zero retries, amplification 1.0
  * naive: amplification ~1.8x with 3x policy — the storm
  * backoff+budget: retries capped at EXACTLY the budget (20% of
    offered load), amplification contained
  * naive buys success with load; backoff trades success for
    containment — the honest three-way trade
  * success + gave_up close the ledger for every policy
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from retry_amplification.run import N_REQUESTS, run  # noqa: E402


def _rows():
    return {r["policy"]: r for r in run()["table"]}


def test_no_retry_zero_amplification():
    r = _rows()["no_retry (fail fast)"]
    assert r["retries_issued"] == 0
    assert r["amplification"] == 1.0


def test_naive_is_the_storm():
    r = _rows()["naive_retry (3x immediate)"]
    assert 1.5 < r["amplification"] < 2.5  # ~1.8x: the amplification
    assert r["retries_issued"] > 300


def test_budget_caps_retries_exactly():
    r = _rows()["exp_backoff + jitter + budget"]
    assert r["retries_issued"] == 0.2 * N_REQUESTS  # EXACTLY the cap


def test_the_three_way_trade():
    """The honest finding: naive buys the best success rate by paying
    the storm; backoff+budget contains the load but gives up more —
    neither dominates, which is why the circuit breaker (stopping
    entirely) completes the pattern."""
    rows = _rows()
    naive = rows["naive_retry (3x immediate)"]
    backoff = rows["exp_backoff + jitter + budget"]
    assert naive["success_rate"] > backoff["success_rate"]
    assert backoff["amplification"] < naive["amplification"]


def test_ledger_closes():
    for r in run()["table"]:
        assert r["completed_successfully"] + r["gave_up"] == N_REQUESTS


def test_success_rates_in_range():
    for r in run()["table"]:
        assert 0.3 < r["success_rate"] < 1.0  # 50% fail-rate scenario


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert len(out["table"]) == 3


def test_deterministic():
    assert run() == run()
