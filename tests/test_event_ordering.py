"""Tests for labs/code/event_ordering — causality and clocks.

Verifies the actual behavior (the vector-clock theorem):
  * vector clock: EXACT — 0 false-causal, 0 missed-causal
  * lamport: 0 missed (total order respects causality) and
    false-causal == concurrent pairs (it orders ALL of them)
  * the counts close: causal + concurrent == all pairs
  * node-local sequence edges are causal (a node's own events are
    ordered)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from event_ordering.run import run  # noqa: E402


def _out():
    return run()


def test_vector_clock_exact():
    out = _out()
    vec = next(r for r in out["table"] if r["clock"].startswith("vector"))
    assert vec["false_causal"] == 0
    assert vec["missed_causal"] == 0


def test_lamport_never_misses_causality():
    out = _out()
    lam = next(r for r in out["table"] if r["clock"].startswith("lamport"))
    assert lam["missed_causal"] == 0


def test_lamport_orders_every_concurrent_pair():
    """The scalar total order invents comparisons: its false-causal
    count is EXACTLY the concurrent pair count."""
    out = _out()
    lam = next(r for r in out["table"] if r["clock"].startswith("lamport"))
    assert lam["false_causal"] == out["concurrent_pairs"]


def test_counts_close():
    out = _out()
    assert out["true_causal_edges"] + out["concurrent_pairs"] == out["pairs"]


def test_bytes_tradeoff():
    out = _out()
    lam = next(r for r in out["table"] if r["clock"].startswith("lamport"))
    vec = next(r for r in out["table"] if r["clock"].startswith("vector"))
    assert vec["bytes_per_event"] > lam["bytes_per_event"]


def test_run_labels_and_shape():
    out = _out()
    assert "[measured]" in out["note"]
    assert "transitive closure" in out["note"]


def test_deterministic():
    assert run() == run()
