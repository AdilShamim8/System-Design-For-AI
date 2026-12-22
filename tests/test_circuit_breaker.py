"""Tests for labs/code/circuit_breaker — X.2's failure isolation.

Verifies the actual behavior:
  * state machine: closed -> open on threshold, half-open after cooldown,
    closed on probe success, open again on probe failure
  * the simulation: the breaker cuts user-visible failures vs bare
  * refused calls are fast-fails (no dependency attempt)
  * the breaker re-closes after the burst (recovery works)
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from circuit_breaker.run import CircuitBreaker, run, simulate  # noqa: E402


def test_state_machine_opens_on_threshold():
    br = CircuitBreaker(failure_threshold=3, cooldown_ms=100)
    for _ in range(3):
        br.record(False)
    assert br.state == "open"


def test_state_machine_half_open_then_closed():
    br = CircuitBreaker(failure_threshold=2, cooldown_ms=100)
    br.record(False)
    br.record(False)
    assert br.state == "open"
    br.tick(ms=150)  # past cooldown
    assert br.allow() is True  # the probe
    br.record(True)
    assert br.state == "closed"


def test_state_machine_probe_failure_reopens():
    br = CircuitBreaker(failure_threshold=2, cooldown_ms=100)
    br.record(False)
    br.record(False)
    br.tick(ms=150)
    br.allow()  # probe
    br.record(False)  # probe fails
    assert br.state == "open"
    assert br.opened_at is not None


def test_open_refuses_before_cooldown():
    br = CircuitBreaker(failure_threshold=2, cooldown_ms=100)
    br.record(False)
    br.record(False)
    br.tick(ms=10)  # still cooling
    assert br.allow() is False


def test_breaker_cuts_user_failures_vs_bare():
    bare = simulate(breaker=False)
    brk = simulate(breaker=True)
    assert bare["user_failures"] == 20
    assert brk["user_failures"] < bare["user_failures"] / 2, brk


def test_breaker_refuses_fast_during_burst():
    brk = simulate(breaker=True)
    assert brk["refused_fast"] > 20, "the burst window must be mostly refused"
    assert brk["attempted"] + brk["refused_fast"] == brk["calls"]


def test_breaker_recovers_after_burst():
    brk = simulate(breaker=True)
    assert brk["final_breaker_state"] == "closed"
    assert brk["succeeded"] > 0


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["mode"] for r in out["table"]] == ["bare", "breaker"]


def test_deterministic():
    assert run() == run()
