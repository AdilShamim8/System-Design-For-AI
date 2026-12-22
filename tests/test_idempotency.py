"""Tests for labs/code/idempotency — C.7's exactly-once effect accounting.

Verifies the actual behavior:
  * the durable ledger lands EXACTLY the intended effect count
  * the memory-only ledger loses duplicates on restart (146 > 100)
  * the no-key strategy re-executes on retries (net > intended)
  * the ledger itself: first execution lands, duplicates suppressed
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from idempotency.run import EffectLedger, run, simulate  # noqa: E402


def test_ledger_first_executes_duplicate_suppressed():
    led = EffectLedger()
    assert led.execute("k1", "e1") is True
    assert led.execute("k1", "e1") is False
    assert led.effects == ["e1"]


def test_durable_strategy_exactly_intended():
    out = simulate("durable", n_episodes=100)
    assert out["effects_landed"] == out["intended_effects"] == 100, out
    assert out["duplicates_suppressed"] > 0  # the retries were absorbed


def test_memory_strategy_leaks_on_restart():
    out = simulate("memory", n_episodes=100)
    assert out["effects_landed"] > 100, "restarts must leak duplicates"
    assert out["effects_landed"] < 240, "but far better than nothing"


def test_none_strategy_duplicates_freely():
    out = simulate("none", n_episodes=100)
    assert out["net_effects"] > 100, "retries without a key re-execute"
    assert out["duplicate_effects"] > 0


def test_durable_beats_memory_beats_none():
    d = simulate("durable")["effects_landed"]
    m = simulate("memory")["effects_landed"]
    n = simulate("none")["net_effects"]
    assert d < m < n


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert [r["strategy"] for r in out["table"]] == ["none", "memory", "durable"]


def test_deterministic():
    assert run() == run()
