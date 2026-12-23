"""Tests for labs/code/load_balancer — 0.4's balancing policies.

Verifies the actual behavior:
  * round-robin balances COUNT, not WORK (equal routed, unequal queues)
  * least-connections sends the most work to the strongest backend
  * least-connections' max queue depth is far below round-robin's
  * hash policy: affinity at the price of imbalance
  * rendezvous redistribution moves only the dead backend's clients;
    modulo reshuffles almost everyone
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from load_balancer.run import (  # noqa: E402
    hash_choice,
    redistribution_on_failure,
    run,
    simulate,
)


def test_round_robin_equal_counts_unequal_queues():
    out = simulate("round_robin")
    routed = list(out["routed"].values())
    assert max(routed) - min(routed) <= 1  # counts equal (100/100/100)
    assert out["final_depths"]["b1"] > 10 or out["final_depths"]["b2"] > 10
    assert out["final_depths"]["b3"] == 0  # the 3x backend idles


def test_least_conn_routes_to_strongest():
    out = simulate("least_conn")
    assert out["routed"]["b3"] > out["routed"]["b1"]  # 3x gets the most
    assert out["routed"]["b3"] > 100


def test_least_conn_beats_round_robin_depth():
    rr = simulate("round_robin")
    lc = simulate("least_conn")
    assert lc["max_backend_depth"] < rr["max_backend_depth"] / 10


def test_hash_affinity_with_imbalance():
    out = simulate("hash")
    routed = list(out["routed"].values())
    assert max(routed) - min(routed) >= 20  # imbalance by client hash (stable-hash value: 24)
    # but the same client always lands on the same backend
    assert hash_choice("client-7", {b: b for b in ("b1", "b2", "b3")}) == \
        hash_choice("client-7", {b: b for b in ("b1", "b2", "b3")})


def test_rendezvous_beats_modulo_on_failure():
    r = redistribution_on_failure()
    assert r["rendezvous_moved"] < r["modulo_moved"]
    assert r["rendezvous_moved"] <= 20  # only b2's share of 40


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["policy"] for r in out["table"]] == ["round_robin", "least_conn", "hash"]
    assert "redistribution" in out


def test_deterministic():
    assert run() == run()
