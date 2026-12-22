"""Tests for labs/code/timeout_retry — the jitter case, measured.

Verifies the actual behavior:
  * fixed retry: the herd stays synchronized (all 40 in the recovery slot)
  * aligned backoff (no jitter): STILL synchronized — the lesson
  * full jitter: the recovery slot sees a fraction of the herd
  * jitter trades tail latency for de-synchronization (last client later)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from timeout_retry.run import DEP_DOWN_UNTIL, run, simulate  # noqa: E402


def test_fixed_retry_stays_synchronized():
    out = simulate("fixed")
    assert out["load_per_slot"]["3"] == 40, out  # whole herd in recovery slot


def test_backoff_without_jitter_still_synchronized():
    """THE lesson: exponential backoff alone does NOT de-synchronize — the
    1-2-4-8 ladders align and the herd hits the recovered dependency in
    the same slot (40 at slot 3)."""
    out = simulate("backoff")
    assert out["load_per_slot"]["3"] == 40, out


def test_jitter_spreads_the_recovery_slot():
    out = simulate("backoff_jitter")
    at_recovery = out["load_per_slot"].get("3", 0)
    assert at_recovery < 20, f"jitter must spread first-successes, got {at_recovery}"


def test_jitter_costs_tail_latency():
    sync = simulate("backoff")
    jitty = simulate("backoff_jitter")
    assert jitty["last_client_success_slot"] > sync["last_client_success_slot"]


def test_all_clients_eventually_succeed():
    for policy in ("fixed", "backoff", "backoff_jitter"):
        out = simulate(policy)
        assert out["never_succeeded"] == 0, (policy, out)


def test_attempt_counts_differ():
    fixed = simulate("fixed")
    backoff = simulate("backoff")
    assert backoff["total_attempts"] < fixed["total_attempts"]


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["policy"] for r in out["table"]] == ["fixed", "backoff", "backoff_jitter"]


def test_deterministic():
    assert run() == run()
