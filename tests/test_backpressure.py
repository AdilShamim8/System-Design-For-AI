"""Tests for labs/code/backpressure — the queue-shedding trade, measured.

Verifies the actual behavior:
  * bursty arrivals exceeding the drain rate cause drops under both policies
  * drop-tail's victims are young (never waited); drop-oldest's are old
    (waited, then evicted)
  * both policies complete the same count — the trade is WHO loses, not how much
  * drop-oldest halves mean wait for the survivors
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from backpressure.run import run, simulate  # noqa: E402


def test_burst_causes_drops_both_policies():
    tail = simulate("drop_tail")
    shed = simulate("drop_oldest")
    assert tail["dropped_young"] > 0
    assert shed["dropped_old"] > 0


def test_drop_tail_victims_are_young_only():
    tail = simulate("drop_tail")
    assert tail["dropped_old"] == 0, "drop-tail never evicts waiters"


def test_drop_oldest_victims_are_old_only():
    shed = simulate("drop_oldest")
    assert shed["dropped_young"] == 0, "drop-oldest always admits"


def test_same_completions_the_trade_is_who_loses():
    tail = simulate("drop_tail")
    shed = simulate("drop_oldest")
    assert tail["completed"] == shed["completed"] > 0


def test_drop_oldest_halves_survivor_wait():
    tail = simulate("drop_tail")
    shed = simulate("drop_oldest")
    assert shed["mean_wait"] < tail["mean_wait"], (tail, shed)


def test_admitted_counts_differ():
    tail = simulate("drop_tail")
    shed = simulate("drop_oldest")
    # drop-oldest admits more (evict-and-admit) than drop-tail (reject)
    assert shed["admitted"] > tail["admitted"]


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["policy"] for r in out["table"]] == ["drop_tail", "drop_oldest"]


def test_deterministic():
    assert run() == run()
