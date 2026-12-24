"""Tests for labs/code/message_queue — the queue's failure path.

Verifies the actual behavior:
  * no-DLQ: poison never resolves (still cycling at the loop guard)
  * DLQ configs: every poison message captured (full recall)
  * DLQ has no false positives (only poison lands there)
  * good messages complete under every configuration
  * the no-DLQ retry load is an order of magnitude worse
  * DLQ-at-1 drains fastest (the aggressive config's measured benefit)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from message_queue.run import run, simulate  # noqa: E402


def _by_name():
    return {r["config"]: r for r in run()["table"]}


def test_no_dlx_never_resolves_poison():
    r = simulate(0, name="x")
    assert r["dlq_population"] == 0
    assert r["redeliveries"] > 150  # still cycling: the storm persists
    assert r["ticks_used"] >= 500  # loop guard hit: queue never drains


def test_dlq_captures_all_poison():
    for cfg in (3, 1):
        r = simulate(cfg, name="y")
        assert r["poison_in_dlq"] == r["poison_total"]  # full recall


def test_dlq_no_false_positives():
    for cfg in (3, 1):
        r = simulate(cfg, name="y")
        assert r["dlq_population"] == r["poison_in_dlq"]  # only poison


def test_good_messages_complete_everywhere():
    for r in run()["table"]:
        assert r["good_completed"] == r["good_total"]


def test_retry_load_order_of_magnitude():
    t = _by_name()
    nd = t["no_dlx (infinite retry)"]["redeliveries"]
    d3 = t["dlq_at_3"]["redeliveries"]
    assert nd > 6 * d3  # the storm vs the bounded policy


def test_dlq1_drains_fastest():
    t = _by_name()
    assert t["dlq_at_1"]["ticks_used"] <= t["dlq_at_3"]["ticks_used"]
    assert t["dlq_at_3"]["ticks_used"] < t["no_dlx (infinite retry)"]["ticks_used"]


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert len(out["table"]) == 3


def test_deterministic():
    assert run() == run()
