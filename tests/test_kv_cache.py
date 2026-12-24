"""Tests for labs/code/kv_cache — the prefill/decode asymmetry.

Verifies the actual behavior:
  * without cache, prefill tokens = full history reprocessed (grows
    quadratically with conversation)
  * with cache, prefill = only new tokens (linear)
  * the attention-work ratio is >= 2x for this conversation
  * per-turn kept-context tracking is exact
  * deterministic double-run
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "labs", "code"))

from kv_cache.run import TURNS, attention_work, run, simulate  # noqa: E402


def test_no_cache_reprocesses_history():
    nc = simulate(False)
    # user turns reprocess ALL prior tokens: 40; (40+120)+60; (…+200)+30
    hist = 0
    expect = 0
    for turn in TURNS:
        if turn["role"] == "user":
            expect += hist + turn["tokens"]
        hist += turn["tokens"]
    assert nc["total_prefill_tokens"] == expect


def test_cache_prefill_is_only_new():
    c = simulate(True)
    expect = sum(t["tokens"] for t in TURNS if t["role"] == "user")
    assert c["total_prefill_tokens"] == expect


def test_cache_beats_no_cache():
    nc, c = simulate(False), simulate(True)
    assert nc["total_attention_pairs"] > 2 * c["total_attention_pairs"]


def test_kept_context_tracking():
    c = simulate(True)
    rows = c["table"]
    assert rows[0]["kept_context"] == 0
    assert rows[1]["kept_context"] == 40  # after turn 1 (40 tokens)
    assert rows[2]["kept_context"] == 160  # +120 assistant


def test_attention_model_direction():
    # more kept context => more work for same new tokens
    assert attention_work(0, 100, 10) < attention_work(0, 200, 10)


def test_run_labels_and_shape():
    out = run()
    assert "[measured]" in out["note"]
    assert "STATED" in out["note"]
    assert [r["config"] for r in out["table"]] == ["no_cache", "cached"]
    assert out["compute_ratio_no_cache_over_cache"] >= 2


def test_deterministic():
    assert run() == run()
